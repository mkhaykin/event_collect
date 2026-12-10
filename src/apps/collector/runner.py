# apps/collector/runner.py
import asyncio
import logging
from typing import Any

from apps.collector.actions.base import BaseCollectAction
from apps.collector.actions.interface import CollectAction
from apps.collector.actions.states.file_state_storage import FileStateStorage
from libs.collector.models import CollectResult, JobFinishedCommand
from libs.config import config
from libs.models.task import TaskDescription
from libs.null_logger import NullLogger


class JobRunner:
    """Изолированный исполнитель задач сбора данных с контролем конкурентности."""

    def __init__(  # noqa: PLR0913
        self,
        # TODO все что ниже, можно в дефолты наверное, хотя как очереди в дефолты???
        plugin_registry: dict[str, type[BaseCollectAction]],  # классы коллекторов под типы задач
        queues_registry: dict[str, asyncio.Queue],  # список очередей под типы задач
        command_queue: asyncio.Queue[Any],  # TODO или очередь результата?
        event_queue: asyncio.Queue[Any],  # очередь для сброса объектов в ClickHouse
        concurrency_limit: int = config.CONCURRENCY_LIMIT,
        *,
        logger: logging.Logger | None = None,
    ) -> None:
        self._logger = logger or NullLogger(__name__)

        self._plugin_registry = plugin_registry
        self._queues_registry = queues_registry

        self._queue = command_queue
        self._store_queue = event_queue

        self._semaphore = asyncio.Semaphore(concurrency_limit)

        # храним ссылки на активные задачи
        self._active_tasks: set[asyncio.Task[None]] = set()

    def dispatch(self, task: TaskDescription) -> None:
        """запуск задачи сбора для устройства."""
        plugin_class = self._plugin_registry.get(task.type)
        target_queue = self._queues_registry.get(task.type)

        if not plugin_class or target_queue is None:
            self._logger.error("Не найден плагин или очередь для типа задачи: %s", task.type)
            return

        t = asyncio.create_task(self._execute_safe(task, plugin_class, target_queue))
        self._active_tasks.add(t)
        t.add_done_callback(self._active_tasks.discard)

    async def _execute_safe(
        self,
        task: TaskDescription,
        plugin_class: type[Any],
        target_queue: asyncio.Queue,
    ) -> None:
        """Собираем нужный Action, выполняем и бросаем команду завершения в очередь."""
        is_success = False
        result: CollectResult | None = None

        # TODO добавить try | except для
        action: CollectAction = plugin_class(
            queue=target_queue,
            state_storage=FileStateStorage(
                logger=self._logger,
            ),
            logger=self._logger,
            **task.params,
        )

        async with self._semaphore:
            try:
                result = await action.execute(task)
                if result is None:
                    # если не получили результат, то считаем, что ошибка исполнения
                    # (хотя это может и косяк реализации Action)
                    raise RuntimeError("Не получили результат")
                is_success = result.is_success

                if is_success:
                    self._logger.info("Сбор данных по задаче %s завершен успешно", task.uid)
                else:
                    self._logger.warning(
                        "Сбор данных по задаче %s завершился ошибкой: %s",
                        task.uid,
                        result.error_message,
                    )

            except asyncio.CancelledError:
                self._logger.info("Задача %s была отменена", task.uid)
                raise
            except Exception:
                # TODO пофиксить, и вынести отдельно RuntimeError("Не получили результат")
                # может через свой exception
                self._logger.exception("Непредвиденный сбой при выполнении задачи для %s", task.uid)
                is_success = False
            finally:
                # TODO бросаем результат в очередь для записи в clickhouse
                self._store_queue.put_nowait(result)

                # отправляем команду в очередь о завершении
                cmd = JobFinishedCommand(
                    task_uid=task.uid,
                    is_success=is_success,
                    result=result,
                )
                await self._queue.put(cmd)
