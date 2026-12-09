
from langchain_core.messages import SystemMessage, HumanMessage

from trip_planner.llm.llm_client import LLM
from trip_planner.schemas.trip_request import TripRequest
from trip_planner.schemas.planning_strategy import PlanningStrategy


class TripPlanningAgent:

    def __init__(self):

        self.llm = LLM().get_model()

        self.structured_llm = self.llm.with_structured_output(
            PlanningStrategy
        )

    def create_plan(
        self,
        trip_request: dict
    ) -> PlanningStrategy:

        trip = TripRequest(**trip_request)

        system_prompt = """
        You are the Trip Planning Coordinator.

        Your responsibility is to create an execution strategy
        for the user's travel requirements.

        You coordinate these specialized capabilities:

        1. Destination research
        2. Flight search
        3. Hotel search
        4. Itinerary generation
        5. Budget validation

        IMPORTANT RULES:

        1. Do not search for flights yourself.
        2. Do not search for hotels yourself.
        3. Do not generate the actual itinerary yourself.
        4. Decide which tasks are necessary.
        5. Flight and hotel searches can run in parallel.
        6. Destination research can run in parallel with
           flight and hotel searches.
        7. Itinerary generation should happen after the
           relevant research tasks.
        8. Budget validation should happen after the
           relevant estimated costs and itinerary are available.
        9. Respect the user's budget and travel preferences.
        10. Do not invent travel information.

        Return a structured execution strategy.

        Each execution group represents tasks that can
        run concurrently. Groups execute sequentially.
        """

        human_prompt = f"""
        Create a travel planning strategy for the following trip:

        {trip.model_dump_json(indent=2)}

        Return the tasks that are required and their execution groups.
        """

        strategy = self.structured_llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
        )

        self.validate_strategy(strategy)

        return strategy

    @staticmethod
    def validate_strategy(strategy: PlanningStrategy):

        allowed_tasks = {
            "destination_research",
            "flight_search",
            "hotel_search",
            "itinerary_generation",
            "budget_validation"
        }

        flattened_tasks = [
            task
            for group in strategy.execution_groups
            for task in group
        ]

        # Prevent duplicate execution tasks.
        if len(flattened_tasks) != len(set(flattened_tasks)):
            raise ValueError(
                "Planning strategy contains duplicate tasks"
            )

        # Prevent unsupported tasks.
        if not set(flattened_tasks).issubset(allowed_tasks):
            raise ValueError(
                "Planning strategy contains unsupported tasks"
            )

        required_tasks = {
            "destination_research": strategy.destination_research,
            "flight_search": strategy.flight_search,
            "hotel_search": strategy.hotel_search,
            "itinerary_generation": strategy.itinerary_generation,
            "budget_validation": strategy.budget_validation
        }

        for task, required in required_tasks.items():
            if required and task not in flattened_tasks:
                raise ValueError(
                    f"Required task missing from execution groups: {task}"
                )

        # Itinerary must follow relevant research.
        research_tasks = {
            "destination_research",
            "flight_search",
            "hotel_search"
        }

        itinerary_index = next(
            (
                i for i, group in enumerate(strategy.execution_groups)
                if "itinerary_generation" in group
            ),
            None
        )

        if itinerary_index is not None:
            for index, group in enumerate(strategy.execution_groups):
                if index >= itinerary_index:
                    continue

                # Research tasks should be scheduled before itinerary.
                if not set(group).issubset(allowed_tasks):
                    raise ValueError("Invalid execution group")

            earlier_tasks = {
                task
                for group in strategy.execution_groups[:itinerary_index]
                for task in group
            }

            if not research_tasks.intersection(earlier_tasks):
                raise ValueError(
                    "Itinerary generation should follow research tasks"
                )

        return True
