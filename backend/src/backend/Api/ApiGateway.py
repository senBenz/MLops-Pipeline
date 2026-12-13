# this api gateway is for the public api 
from fastapi import FastAPI
from loguru import logger
import datetime as date
import uvicorn
class ApiGateway:
    _api_gateway = None
    def log_function(func):
       def wrapper(*args,**kwargs):
          logger.info(f"the public backend has been invoked {date.datetime}")
          return func(*args,**kwargs)
       return wrapper
    @log_function
    def __init__(self):
        try:
         ApiGateway._api_gateway = FastAPI(
            title="Backend Public",
            description= 
             """
              This is for the public agi gateway for the pubic agent 
              to put the document into the bucket  also to validate the iformation of the. files

             """,
             version="1.0.0",
             docs_url="/docs",
             redoc_url="/redoc",
             openapi_url="openapi.json"
         )
        except RuntimeError as error:
           logger.error(f"error when invoke the api gateway of the public backend {error}")
    def RunApiGateway(self):
       uvicorn.run("backend.Api.ApiGateway:app",host="0.0.0.0",reload=True, use_colors=False)