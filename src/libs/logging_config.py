from litestar.logging import LoggingConfig

logging_config = LoggingConfig(
    formatters={
        "standard": {
            "format": "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
    },
    handlers={
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
        },
    },
    loggers={
        "litestar": {
            "level": "DEBUG",
            "handlers": ["console"],
            "propagate": False,
        },
    },
    root={
        "level": "DEBUG",
        "handlers": ["console"],
    },
    log_exceptions="always",
)
