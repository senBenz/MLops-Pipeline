# here we define our second api is invoke the agent of the data 
# the api it's gonna be /api_v1/agent_data/ivoke

# import Module
from fastapi import APIRouter
from fastapi import HTTPException, WebSocketException
from loguru import logger as log
class AgentData:
    def __init__(self):
        try:
         pass
        except RuntimeError as error:
            log.error(f"error where init the router / health {error}")
            raise
    # the api health
    async def ApiHealth():
         try:
             pass
             # the logic of the status of the agent 
         except HTTPException  as errorhttp:
             log.error(f"error wh")
             raise HTTPException(status_code=404, detail="api health error")
