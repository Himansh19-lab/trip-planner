from langgraph.graph import StateGraph, START, END
from typing import TypedDict, List, Annotated, Dict
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver

from src.trip_planner.llm.llm_client import LLM
from src.trip_planner.utils.logger import Logger


logger = Logger(name="WORKFLOW",log_file='workflow',level='debug')

class ChatState(TypedDict):
    messages : Annotated[List[str],add_messages]


class Nodes:

    def __init__(self):
        self.llm = LLM().get_model()

    def chat_node(self,state: ChatState) -> Dict:
        try:
            messages = state['messages']
            response  = self.llm.invoke(messages)
            return {
                'messages' : [response]
            }
        
        except Exception as e:
            logger.error(f"Unexpected error found during chat node creation")
            logger.error(e)
            raise



class WorkFlow():

    def __init__(self):
        logger.info("Initilize workflow")
        self.nodes = Nodes()
        self.graph = None

    def get_graph(self) -> StateGraph:
        logger.info("Intializes graphs")
        return StateGraph(ChatState)
            
    def add_nodes(self):
        logger.info("Adding nodes to the workflow")
        self.graph.add_node('chat_node',self.nodes.chat_node)
        

    def add_edges(self):
        logger.info("Adding edges to workflow")
        self.graph.add_edge(START,'chat_node')
        self.graph.add_edge('chat_node',END)
       

    def compile(self):
        self.graph = self.get_graph()
        self.add_nodes()
        self.add_edges()
        chatbot = self.graph.compile(checkpointer= InMemorySaver() )
        logger.info("workflow compiled ")
        return chatbot



