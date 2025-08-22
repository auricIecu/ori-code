import logging

def setup_logger(name: str):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Evita duplicados si ya tiene handlers
    if not logger.handlers:
        ch = logging.StreamHandler()
        formatter = logging.Formatter('[%(asctime)s] %(levelname)s in %(module)s: %(message)s')
        ch.setFormatter(formatter)
        logger.addHandler(ch)

    # Importante: propaga al root logger para que lo capture Uvicorn si es necesario
    logger.propagate = True

    return logger
