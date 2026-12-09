
from typing import TypedDict, Optional

from langgraph.graph import StateGraph, START, END

from trip_planner.agents.trip_understanding_agent import (
    TripUnderstandingAgent
)
from trip_planner.agents.trip_planning_agent import (
    TripPlanningAgent
)


class TripState(TypedDict, total=False):

    user_message: str

    trip_request: dict

    missing_information: list[str]

    requirements_complete: bool
    
    planning_strategy : dict

    assistant_message: str


class TripWorkflow:

    def __init__(self, checkpointer=None):

        self.trip_understanding_agent = TripUnderstandingAgent()

        self.trip_planning_agent = TripPlanningAgent()

        self.checkpointer = checkpointer

        self.graph = None

    # -----------------------------------------
    # Node 1: Understand trip requirements
    # -----------------------------------------

    def understand_trip(self, state: TripState):

        user_message = state.get("user_message", "")

        existing_request = state.get("trip_request", {})

        trip_request = (
            self.trip_understanding_agent.extract_requirements(
                user_message=user_message,
                existing_request=existing_request
            )
        )

        trip_data = trip_request.model_dump()

        # Required information for initial planning.
        required_fields = [
            "destination",
            "starting_location",
            "duration_days",
            "travelers"
        ]

        missing_information = [
            field
            for field in required_fields
            if trip_data.get(field) is None
        ]

        return {
            "trip_request": trip_data,
            "missing_information": missing_information,
            "requirements_complete": len(missing_information) == 0
        }

    # -----------------------------------------
    # Node 2: Ask follow-up question
    # -----------------------------------------

    def ask_followup(self, state: TripState):

        missing = state.get("missing_information", [])

        questions = {
            "destination": "Where would you like to travel?",
            "starting_location": "Which city will you start your journey from?",
            "duration_days": "How many days would you like to travel?",
            "travelers": "How many people will be travelling?"
        }

        question = "\n".join(
            f"- {questions[field]}"
            for field in missing
        )

        return {
            "assistant_message": (
                "I'd be happy to help plan your trip! "
                "I need a little more information:\n\n"
                f"{question}"
            )
        }

    # -----------------------------------------
    # Node 3: Requirements collected
    # -----------------------------------------

    def requirements_ready(self, state: TripState):

        return {
            "assistant_message": (
                "Great! I have collected your trip requirements.\n\n"
                f"**Trip details:**\n"
                f"- Destination: {state['trip_request']['destination']}\n"
                f"- Starting location: {state['trip_request']['starting_location']}\n"
                f"- Duration: {state['trip_request']['duration_days']} days\n"
                f"- Travellers: {state['trip_request']['travelers']}\n\n"
                "Your trip requirements are ready for the planning stage."
            )
        }

    # -----------------------------------------
    # Conditional routing
    # -----------------------------------------

    def route_after_understanding(self, state: TripState):

        if state.get("requirements_complete"):
            return "ready"

        return "followup"


    #--------- Trip Planning agent ---------
    def create_planning_strategy(self, state: TripState):

        trip_request = state["trip_request"]

        strategy = self.trip_planning_agent.create_plan(
            trip_request=trip_request
        )

        return {
            "planning_strategy": strategy.model_dump(),
            "assistant_message": (
                "Your trip requirements are complete. "
                "I've prepared the travel planning strategy."
            )
        }
        
    # -----------------------------------------
    # Build graph
    # -----------------------------------------

    def build_graph(self):

        workflow = StateGraph(TripState)

        workflow.add_node(
            "understand_trip",
            self.understand_trip
        )

        workflow.add_node(
            "ask_followup",
            self.ask_followup
        )

        workflow.add_node(
            "requirements_ready",
            self.requirements_ready
        )

        workflow.add_node(
            "create_planning_strategy",
            self.create_planning_strategy
        )

        workflow.add_edge(
            START,
            "understand_trip"
        )

        workflow.add_conditional_edges(
            "understand_trip",
            self.route_after_understanding,
            {
                "ready": "create_planning_strategy",
                "followup": "ask_followup"
            }
        )

        workflow.add_edge("ask_followup", END)

        workflow.add_edge("create_planning_strategy", END)

        self.graph = workflow.compile(
            checkpointer=self.checkpointer
        )

        return self.graph

    # -----------------------------------------
    # Execute graph
    # -----------------------------------------

    def invoke(self, user_message: str, thread_id: str):

        if self.graph is None:
            self.build_graph()

        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        return self.graph.invoke(
            {
                "user_message": user_message
            },
            config=config
        )
