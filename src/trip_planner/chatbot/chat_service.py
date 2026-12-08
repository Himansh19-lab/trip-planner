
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
        self.titles = {}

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
            
    def save_title(self, first_message, thread_id):

        raw_content = getattr(first_message, "content", "").strip()

        if not raw_content:
            title = "New Chat"

        elif len(raw_content) <= 20:
            title = raw_content

        else:
            prompt = f"""
            Summarize the following message into a short chat title.
            Strict limit: maximum 20 characters.
            Output only the title, without quotes or punctuation.

            Message:
            {raw_content}
            """

            try:
                response = LLM().get_model().invoke(prompt)
                title = response.content.strip().strip("\"'.")

                title = title[:20].rstrip() or raw_content[:20]

            except Exception:
                logger.exception("Title generation failed")
                title = raw_content[:20]

        self.titles[thread_id] = title

        logger.info(f"Saved title: {thread_id} -> {title}")

        return title


    def get_title(self, thread_id):
        return self.titles.get(thread_id)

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