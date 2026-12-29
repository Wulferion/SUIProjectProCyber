import json
import logging
import os
from contextvars import ContextVar


trace_call_id = ContextVar("trace_call_id", default=None)


def write_trace(source, event, **fields):
    path = os.environ.get("VEEAM_TRACE_FILE")
    if not path:
        return

    line = json.dumps({"source": source, "event": event, **fields}, default=str)
    try:
        with open(path, "a", encoding="utf-8") as trace:
            trace.write(line + "\n")
    except OSError:
        logging.getLogger(__name__).exception("Unable to append evaluation trace")


def addLoggingLevel(levelName, levelNum, methodName=None):
    """
    Comprehensively adds a new logging level to the `logging` module and the
    currently configured logging class.

    `levelName` becomes an attribute of the `logging` module with the value
    `levelNum`. `methodName` becomes a convenience method for both `logging`
    itself and the class returned by `logging.getLoggerClass()` (usually just
    `logging.Logger`). If `methodName` is not specified, `levelName.lower()` is
    used.

    To avoid accidental clobberings of existing attributes, this method will
    raise an `AttributeError` if the level name is already an attribute of the
    `logging` module or if the method name is already present 

    Example
    -------
    >>> addLoggingLevel('TRACE', logging.DEBUG - 5)
    >>> logging.getLogger(__name__).setLevel("TRACE")
    >>> logging.getLogger(__name__).trace('that worked')
    >>> logging.trace('so did this')
    >>> logging.TRACE
    5

    """
    if not methodName:
        methodName = levelName.lower()

    if hasattr(logging, levelName):
        return
    if hasattr(logging, methodName):
        return
    if hasattr(logging.getLoggerClass(), methodName):
        return

    # This method was inspired by the answers to Stack Overflow post
    # http://stackoverflow.com/q/2183233/2988730, especially
    # http://stackoverflow.com/a/13638084/2988730
    def logForLevel(self, message, *args, **kwargs):
        if self.isEnabledFor(levelNum):
            self._log(levelNum, message, args, **kwargs)
    def logToRoot(message, *args, **kwargs):
        logging.log(levelNum, message, *args, **kwargs)

    logging.addLevelName(levelNum, levelName)
    setattr(logging, levelName, levelNum)
    setattr(logging.getLoggerClass(), methodName, logForLevel)
    setattr(logging, methodName, logToRoot)

# Inits

addLoggingLevel("SUCCESS", logging.INFO + 1, "success")
addLoggingLevel("FAILED", logging.ERROR + 1, "failed")
addLoggingLevel("TRACE", logging.DEBUG - 5, "trace")

class ColorFormatter(logging.Formatter):

    grey = "\x1b[38;20m"
    green = "\x1b[32;20m"
    blue = "\x1b[34;20m"
    yellow = "\x1b[33;20m"
    red = "\x1b[31;20m"
    bold_red = "\x1b[31;1m"
    reset = "\x1b[0m"
    format = "[%(asctime)s] - %(levelname)s - %(message)s"

    FORMATS = {
        logging.DEBUG: blue + format + " [[ %(filename)s : %(lineno)d -> %(funcName)s]] " + reset,
        logging.INFO: grey + format + reset,
        logging.WARNING: yellow + format + reset,
        logging.ERROR: red + format + reset,
        logging.CRITICAL: bold_red + format + reset,
        logging.SUCCESS: green + format + reset,
        logging.FAILED: red + format + reset,
        logging.TRACE: blue + format + " [[ %(filename)s : %(lineno)d -> %(funcName)s]] " + reset,
    }

    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt)
        return formatter.format(record)
    
class FileFormatter(logging.Formatter):

    format = "[%(asctime)s] - %(levelname)s - %(message)s"

    FORMATS = {
        logging.DEBUG: format + " [[ %(filename)s : %(lineno)d -> %(funcName)s]] ",
        logging.INFO:  format,
        logging.WARNING: format,
        logging.ERROR: format,
        logging.CRITICAL: format,
        logging.SUCCESS: format,
        logging.FAILED: format,
        logging.TRACE: format + " [[ %(filename)s : %(lineno)d -> %(funcName)s]] ",
    }

    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt)
        return formatter.format(record)

def string_2_loglevel(level):
    """
    Convert a string to a log level.
    :param level: The string to convert.
    :return: The log level.
    """
    if level.lower() == "debug":
        return logging.DEBUG
    elif level.lower() == "info":
        return logging.INFO
    elif level.lower() == "warning":
        return logging.WARNING
    elif level.lower() == "error":
        return logging.ERROR
    elif level.lower() == "critical":
        return logging.CRITICAL
    elif level.lower() == "success":
        return logging.SUCCESS
    elif level.lower() == "failed":
        return logging.FAILED
    elif level.lower() == "trace":
        return logging.TRACE
    else:
        raise ValueError(f"Log level {level} not found.")
    
def init_logger(name, level="INFO", file_name=None):
    """
    Initialize a logger with a specific name and level.
    :param name: The name of the logger.
    :param level: The level of the logger.
    :param file_name: The name of the file to log to. If None, logs to console.
    :return: The logger.
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    if file_name:
        file_handler = logging.FileHandler(file_name)
        file_handler.setFormatter(FileFormatter())
        logger.addHandler(file_handler)
    
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(ColorFormatter())
    logger.addHandler(console_handler)
    
    return logger

def get_logger(name):
    """
    Get a logger with a specific name.
    :param name: The name of the logger.
    :return: The logger.
    """
    return logging.getLogger(name)

def set_log_level(logger, level):
    """
    Set the log level of a logger.
    :param logger: The logger to set the level for.
    :param level: The level to set.
    """
    logger.setLevel(level)
    for handler in logger.handlers:
        handler.setLevel(level)

def log(message: str, level: str = "info", name: str = "veeamstat"):
    """
    Log a message with a specific level.
    :param logger: The logger to log to.
    :param level: The level to log at.
    :param message: The message to log.
    """
    logger = get_logger(name)

    if level == "debug":
        logger.debug(message)
    elif level == "info":
        logger.info(message)
    elif level == "warning":
        logger.warning(message)
    elif level == "error":
        logger.error(message)
    elif level == "critical":
        logger.critical(message)
    elif level == "success":
        logger.success(message)
    elif level == "failed":
        logger.failed(message)
    elif level == "trace":
        logger.trace(message)
