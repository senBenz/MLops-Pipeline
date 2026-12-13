from pydantic_settings import BaseSettings , SettingsConfigDict
from loguru import logger as log
from zenml.client import Client
class Settings(BaseSettings):
    LLMPROVIDER: str
    LOCALSTACK_AUTH_TOKEN: str
    AWS_DEFAULT_REGION: str
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    S3_ENDPOINT_URL: str
    S3_BUCKET_NAME: str
    model_config = SettingsConfigDict(env_file=".env",env_file_depth="utf-8")
    @classmethod
    def load_env(cls)->"Settings":
          try:
               # try first to load from zenml Secret
               settings_dict = Client().get_secret("AgentOpsSecret")
               if(settings_dict.secret_values is not None):
                    return Settings(**settings_dict.secret_values)
               else:
                    return cls()
          except ValueError as error: 
               log.error(f"error where load the env file from .env file {error}")
               raise
    # export the secret key to ZenmL
    def export_key(self)->None:
         # turn the value of the api key into dict of secret key to be load into the zenMl
        env_vers = self.model_dump()
        for key , values in env_vers.items():
              env_vers[key] = str(values)
        try:
             Client().create_secret(name="AgentOpsSecret",values=env_vers)
             if (Client().get_secret("AgentOpsSecret") is not None):
                  log.success(f"the secret has been loaded to the ZenMl successfuly ")
        except RuntimeError as error:
             log.error(f"error when try export the env into ZenMl {error}")


         
    
               