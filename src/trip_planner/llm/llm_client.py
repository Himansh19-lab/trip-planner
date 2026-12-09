

from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from pydantic import BaseModel, Field
import os 
import yaml
from pathlib import Path

from src.trip_planner.utils.logger import Logger

load_dotenv()

logger = Logger(name="LLM",log_file="llm.log",level="debug")

class ModelConfig(BaseModel):
    provider: str 
    model_name: str
    api_key_env: str
    temperature: float = Field(description="Temperature of the model", default=0.2, gt=0,le=2)


class LLM():
    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = Path(__file__).resolve().parents[3] / "config" / "config.yaml"
        self.config_path = Path(config_path)
        self.config= self._load_config()


    def _load_config(self) -> ModelConfig:
        try:
            with open(self.config_path, "r", encoding="utf-8") as file:
                config = yaml.safe_load(file)

            return ModelConfig(**config['llm'])
        except:
            logger.error("Error encountered during loading config file")
     
        

    def get_model(self):

        try:
            api_key = os.getenv(self.config.api_key_env)
            if not api_key:
                logger.error(f"Missing api key  {self.config.api_key_env} for provider {self.config.provider}")
                raise 

            model = init_chat_model(
                model= self.config.model_name,
                model_provider=self.config.provider,
                api_key = api_key
                #temperature = self.config.temperature

            )
            return model
        except Exception as e:
            logger.error(f"Error while LLM initialization")
            logger.error(e)
            raise


if __name__ == "__main__":
    llm = LLM()
    print(llm.config)
    model = llm.get_model()
    result = model.invoke("hello ")
    print(result.content)


