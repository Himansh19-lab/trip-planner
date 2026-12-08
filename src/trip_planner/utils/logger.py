import logging
from pathlib import Path

class Logger:
    
    LOG_DIRECTORY = Path(__file__).resolve().parents[3] / "logs"
    
    def __init__(self, name: str, log_file: str, level: str):

        Logger.LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)

        self.dict_level = {
            'debug': logging.DEBUG,
            'info' : logging.INFO,
            'warning' : logging.WARNING,
            'error' : logging.ERROR,
            'critical' : logging.CRITICAL
        }
        self.name = name
        self.log_file = log_file
        self.level = self.dict_level.get(level.lower(),logging.DEBUG)

        self.logger = logging.getLogger(self.name)
        self.logger.setLevel(self.level)
        self.setup()

    def setup(self):
        if self.logger.handlers:
            return
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

        console_handler = logging.StreamHandler()
        console_handler.setLevel(self.level)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

        file_handler = logging.FileHandler(Logger.LOG_DIRECTORY / self.log_file,mode ='w')
        file_handler.setLevel(self.level)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

        self.logger.propagate = False

    def debug(self, message):
        self.logger.debug(message)

    def info(self,message):
        self.logger.info(message)

    def warning(self,message):
        self.logger.warning(message)

    def error(self,message):
        self.logger.error(message)

    def critical(self, message):
        self.logger.critical(message)