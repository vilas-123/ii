import os
import sys
import yaml
import logging
from logging.handlers import RotatingFileHandler
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', datefmt='%d-%b-%Y %I:%M:%S %p')
# logging.getLogger('socketIO-client').setLevel(logging.ERROR)
# logging.getLogger('tweepy').setLevel(logging.ERROR)

class Logger:

    @staticmethod
    def init_logger(class_name):
        """Reads the log.yml file change the logging level according to the config."""
        if not os.path.exists("logs"): os.makedirs("logs")
        with open('common/logger_config.yml') as f:
            config = yaml.load(f, Loader=yaml.FullLoader)
        logger = logging.getLogger(class_name)
        all_handlers = []
        for handler in logger.handlers:
            all_handlers.append(handler)
        for handler in all_handlers:
            logger.removeHandler(handler)
        if class_name in config and config[class_name]['file']:
            if not len(logger.handlers):
                handler = RotatingFileHandler('logs/{}.log'.format(class_name), maxBytes=1024, backupCount=0)
                handler.setFormatter(formatter)
                logger.addHandler(handler)
            logger.propagate = False
        if class_name not in config:
            if 'default' in config:
                if config['default']['file']:
                    handler = RotatingFileHandler('logs/{}.log'.format(class_name), maxBytes=1024, backupCount=0)
                    handler.setFormatter(formatter)
                    logger.addHandler(handler)
                    level = logging.getLevelName(config['default']['log_level'])
                    logger.setLevel(level)
                else:
                    handler = logging.StreamHandler(sys.stdout)
                    handler.setFormatter(formatter)
                    logger.addHandler(handler)
                    level = logging.getLevelName(config['default']['log_level'])
                    logger.setLevel(level)
            else:
                logger.addHandler(logging.StreamHandler(sys.stdout))
                logger.setLevel(logging.DEBUG)

        if class_name in config and not config[class_name]['file']:
            handler = logging.StreamHandler(sys.stdout)
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        if class_name in config and 'log_level' in config[class_name]:
            level = logging.getLevelName(config[class_name]['log_level'])
            logger.setLevel(level)
        return logger
