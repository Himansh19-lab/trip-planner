from PIL import ExifTags
from pyarrow.parquet.core import exc
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, List, Annotated, Dict
from langgraph.graph.message import add_messages
from langgraph.checkpoint.postgres import PostgresSaver
from langchain_core.messages import AnyMessage
import os 
import psycopg
from psycopg.rows import dict_row

from src.trip_planner.llm.llm_client import LLM
from src.trip_planner.utils.logger import Logger


logger = Logger(name="WORKFLOW",log_file='workflow',level='debug')

# =====================================================
# CHAT STATE
# =====================================================

class ChatState(TypedDict):
    messages : Annotated[List[AnyMessage],add_messages]


# =====================================================
# Nodes
# =====================================================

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


# =====================================================
# WORKFLOW
# =====================================================

class WorkFlow():

    def __init__(self):
        logger.info("Initilize workflow")
        self.nodes = Nodes()
        self.graph = None
        self.connection = None
        self.checkpointer = None
    
    # ---------------------------------------------
    # Postgres checkpointer
    # ---------------------------------------------
    def get_checkpoint(self):
        """
        This method is to get the database URL from .env file and 
        establish the connection between the code and the postgres database.
        """
        try:
            database_url = os.getenv("DATABASE_URL")
            if not database_url:
                logger.error("DATABASE URL is missing in environment ")
                raise
            self.connection = psycopg.connect(database_url, autocommit=True, row_factory=dict_row)
            self.checkpointer = PostgresSaver(self.connection)
            self.checkpointer.setup()
            return self.checkpointer      
        except Exception as e:
            logger.error(f"Unexpected error occurs during extracting database URL from environment : {e}")  
            raise 


    # ---------------------------------------------
    # Graph Initialization
    # ---------------------------------------------
    def get_graph(self) -> StateGraph:
        try:
            logger.info("Intializes graphs")
            return StateGraph(ChatState)
        except Exception as e:
            logger.error(f"Error occurred during initializing the Graphs  : {e}")
            raise
        
    # ---------------------------------------------
    # Anding Nodes and Edges to the Graph
    # ---------------------------------------------

    def add_nodes(self):
        try:
            logger.info("Adding nodes to the workflow")
            self.graph.add_node('chat_node',self.nodes.chat_node)
        except Exception as e:
            logger.error(f"Error occurred during adding the nodes in the graph : {e}")
            raise
        

    def add_edges(self):
        try:
            logger.info("Adding edges to workflow")
            self.graph.add_edge(START,'chat_node')
            self.graph.add_edge('chat_node',END)
        except Exception as e:
            logger.error(f"Error occurred during connecting the nodes in the graph : {e}")
            raise

    # ---------------------------------------------
    # Graph Compilations
    # ---------------------------------------------
    def compile(self):
        try:
            self.graph = self.get_graph()
            self.add_nodes()
            self.add_edges()
            checkpointer = self.get_checkpoint()
            chatbot = self.graph.compile(checkpointer= checkpointer )
            logger.info("workflow compiled ")
            return chatbot
        except Exception as e:
            logger.error(f"Error occurred during compiling the workflow :   {e}")
            raise



