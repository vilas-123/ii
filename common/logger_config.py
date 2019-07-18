import logging
import coloredlogs

def init_logger():
    logging.getLogger('socketIO-client').setLevel(logging.ERROR)
    log_format = "%(asctime)s - %(levelname)s - %(message)s"
    logging.basicConfig(level=logging.DEBUG)
    coloredlogs.install(fmt=log_format, datefmt='%d-%b-%Y %I:%M:%S %p')
    return logging
