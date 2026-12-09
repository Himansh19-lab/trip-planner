


from langchain_core.messages import HumanMessage

from src.trip_planner.chatbot.workflow import WorkFlow
from src.trip_planner.utils.logger import Logger


logger = Logger(name="chat_service", log_file='chat_service.log',level='debug')


class ChatBot:
    def __init__(self):
        logger.info("Initializing chatbot")
        self.workflow  = WorkFlow()
        self.chatbot  = self.workflow.compile()

    # ==========================================
    # GET CONVERSATION HISTORY
    # ==========================================

    def get_history(self,thread_id: str):
        config = {
            "configurable" : {
                "thread_id": thread_id
            }
        }
        state = self.chatbot.get_state(config)
        return state.values.get("messages",[])
    
    # ==========================================
    # GET ALL THREADS FROM POSTGRESQL
    # ==========================================

    def get_all_threads(self):
        try:
            checkpointer = self.workflow.checkpointer
            thread_ids = set()
            for checkpoint in checkpointer.list(None):
                thread_id = (checkpoint.config.get("configurable",{}).get("thread_id"))
                if thread_id:
                    thread_ids.add(thread_id)
            return thread_ids
        except Exception as e:
            logger.error(f"Error occur during retrieving threads : {e}")
            raise
            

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
    user_input = "What is my name"
    chatbot = ChatBot()
    response = chatbot.invoke(user_input)
    print(response)