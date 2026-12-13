from fastapi import APIRouter
from loguru import logger as log
from fastapi import HTTPException

class UploadDocs:
    _router = None
    def __init__(self):
        try:
         if UploadDocs._router is None:
            UploadDocs._router = APIRouter(
               prefix="/upload",
               tags=["docs"]
            )
        except RuntimeError as error:
            log.info(f"error when try to init the router to upload the docs")
            raise
    # upload docs into the s3 bucket 
    async def UploadDocs():
       try:
        pass
       except HTTPException as errorhttp:
          log.error(f"error when invoke the http for the upload docs into pds {errorhttp}")
          raise