# boto3 is a library to interact with any object storage as an s3 bucket
from loguru import logger as log
from datetime import date, datetime
from boto3 import exceptions
class Mino:
    # log_function
    def log_function(func):
        def wrapper(*args,**kwargs):
            log.info(f"the object storage has been invoke {datetime}")
            return func(*args,**kwargs)
        return wrapper
    @log_function
    def __init__(self):
        try:
            pass
        except exceptions.Boto3Error as error:
            log.info(f"error where init the connexion between python sdk et minio")
        