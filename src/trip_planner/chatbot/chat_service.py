
from langchain_core.messages import HumanMessage

from src.trip_planner.chatbot.workflow import WorkFlow
from src.trip_planner.utils.logger import Logger
from src.trip_planner.llm.llm_client import LLM

logger = Logger(name="chat_service", log_file='chat_service.log',level='debug')


class ChatBot:
    def __init__(self):
        logger.info("Initializing chatbot")
        self.workflow  = WorkFlow()
        self.chatbot  = self.workflow.compile()
        self.threads = []


    def get_history(self,thread_id: str):
        config = {
            "configurable" : {
                "thread_id": thread_id
            }
        }
        state = self.chatbot.get_state(config)
        return state.values.get("messages",[])
    
    def get_all_threads(self):
        return self.threads

    def store_thread(self,thread_id):
        if thread_id not in self.threads:
            self.threads.append(thread_id)
            logger.info(f"Thread registered: {thread_id}")
            

    def invoke(self, user_input, thread_id: str = "user_001"):
        try:
            response = self.chatbot.invoke(
            {
                "messages": [
                    HumanMessage(content=user_input)
                ]
            },
            config={
                    "configurable": {
                        "thread_id": thread_id
                    }
                }
        )
            return response
        except Exception as e:
            logger.error(f"Unexpected error found during Chatbot invoke {e}")
            raise

    def stream(self,user_input,thread_id: str  = "user_001"):
        try:
            response = self.chatbot.stream(
            {
                "messages": [
                    HumanMessage(content=user_input)
                ]
            },
            config={
                        "configurable": {
                            "thread_id": thread_id
                        }
                    }, 
            stream_mode = "messages"
            
        )
            return response
        except Exception as e:
            logger.error(f"Unexpected error found during Chatbot stream {e}")
            raise


if __name__ == "__main__":
    user_input = "Hello, I want to plan a trip"
    chatbot = ChatBot()
    response = chatbot.invoke(user_input)
    print(response)