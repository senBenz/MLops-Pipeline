# here we define our first api is health api to check the status of the agent data 
# for the context we have 3 state of the agent data (available , no available , down)
# the api it's gonna be /api_v1/agent_data/health

# import Module
from fastapi import APIRouter
from fastapi import HTTPException, WebSocketException
from loguru import logger as log
class AgentApiHealth:
    _router = None
    def __init__(self):
        try:
         if AgentApiHealth._router is None:
            AgentApiHealth._router = APIRouter(
               prefix="",
               tags=["health"]
            )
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
