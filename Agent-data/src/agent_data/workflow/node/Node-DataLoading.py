# This file ( tools ) it's gonna be used to load the data from minio when a new data has been loaded into minio
import pandas as pd
from loguru import logger as log
class LoadData:
    def __init__(self):
        try:
         
         pass
        except RuntimeError as error:
            log.error(f"error when try to init the runtime error {error}")