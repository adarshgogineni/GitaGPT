import logging
import sys


def configure_logging(environment: str = "development"):
    """
    Configure structured logging for the application.

    Args:
        environment: The environment name ("development", "production", etc.)
    """

    # Set log level based on environment
    log_level = logging.INFO if environment == "production" else logging.DEBUG

    # Create console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(log_level)

    # Create formatter
    # For production, you could use JSON formatter for better log parsing
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s - %(name)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    handler.setFormatter(formatter)

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Remove existing handlers to avoid duplicates
    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    # Silence noisy libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("chromadb").setLevel(logging.INFO)

    # Log configuration
    root_logger.info(f"Logging configured for {environment} environment (level: {logging.getLevelName(log_level)})")
