# here we define our first api gateway for the Agent Data to be invoke by the main aget
# api 1 : /api/agent-data : to be invoke by data agent
# api 2 : /api/health : to check the health of the agent data

from fastapi import FastAPI
from loguru import logger as log
import datetime as data
import uvicorn
class Apigateway:
    _api_gateway = None
    #------------log function --------------#
    def log_function(func):
        def wrapper(*args,**kwargs):
           log.info(f"request reseivce by the api gateway of the data agent on {data.datetime}")
           return func(*args,**kwargs)
        return wrapper
    @log_function
    def __init__(self):
        try:
         Apigateway._api_gateway = FastAPI(
            title="Agent Data",
            description=
            """ 
            This is for configuration the Agent Data as Api Gateway (Entry Point ) to invoke the agent data for every
            communication bewtween the main agent and the agent data
            """,
            version="1.0.0",
            docs_url="/docs",
            redoc_url="/redoc",
            openapi_url="/openapi.json"
         )
        except RuntimeError as error:
            log.error(f"error when try to init the api gateway of the agent data {error}")
    # ------ run the api gateway function -------- #
    def run_api_gateway(self):
        uvicorn.run("agent_data.api.ApiGateway.py:app",host="0.0.0.0", port=8000, reload=True, use_colors=False)
       
       