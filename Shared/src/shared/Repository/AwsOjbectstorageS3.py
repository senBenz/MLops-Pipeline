# boto3 is a library to interact with any object storage as an s3 bucket
from loguru import logger as log
from datetime import date, datetime
from boto3 import exceptions
import boto3
from shared.Setting import Settings
from botocore.exceptions import ClientError 

class AwsObjectStorage:
    _s3_object = None
    _ressource = None
    # log_function
    def log_function(func):
        def wrapper(*args,**kwargs):
            log.info(f"the object storage has been invoke {datetime}")
            return func(*args,**kwargs)
        return wrapper
    # This function is to etablish the connection into the s3 and create the bucket 
    @log_function
    def __init__(self):
        try:
            settings = Settings().load_env()
            if(settings is not None):
                log.info(f"the settings has been loaded {settings}")
                # etablish the connection bewteen sdk aws s3 and our programme pytho
                AwsObjectStorage._s3_object = boto3.resource(
                    "s3",
                     endpoint_url=settings.S3_ENDPOINT_URL,
                     aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                     aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                     region_name=settings.AWS_DEFAULT_REGION,
                )
                s3_exist = any(
                    buckets.name==settings.S3_BUCKET_NAME 
                    for  buckets in AwsObjectStorage._s3_object.buckets.all()
                )
                if not s3_exist:
                    AwsObjectStorage._s3_object.create_bucket(Bucket=settings.S3_BUCKET_NAME)
        except ClientError as error:
            log.info(f"error where init the connexion between python sdk et minio {error}")
    # this function is to upload document into the s3_bucket 
    def upload_file(self,file_name , bucket , object_name = None)->None:
        try:
         # upload the file into bucket 
         pass
        except RuntimeError as error:
            log.error(f"error when try to upload the file into bucket")
            raise(error)

AwsObjectStorage()