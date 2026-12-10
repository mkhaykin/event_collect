CREATE TABLE IF NOT EXISTS collect_results (
    -- Идентификаторы цели опроса
    device_uid String,
    device_ip String,

    -- Статус и логирование ошибок
    is_success UInt8,
    error_message LowCardinality(String),

    -- Временные метрики
    started_at DateTime64(3, 'UTC'),
    finished_at DateTime64(3, 'UTC'),

    -- Количественные метрики (-1 = не посчитано)
    collected_rows Int64,
    collected_bytes Int64,

    -- Рантайм-контекст (сырой JSON)
    payload String

) ENGINE = MergeTree()
PARTITION BY toYYYYMM(started_at)
ORDER BY (device_uid, started_at);
