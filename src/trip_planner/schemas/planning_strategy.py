
from typing import Literal

from pydantic import BaseModel, Field


class PlanningStrategy(BaseModel):

    destination_research: bool = Field(
        description="Whether destination and attraction research is required"
    )

    flight_search: bool = Field(
        description="Whether flight search is required"
    )

    hotel_search: bool = Field(
        description="Whether hotel search is required"
    )

    itinerary_generation: bool = Field(
        description="Whether a day-wise itinerary is required"
    )

    budget_validation: bool = Field(
        description="Whether the overall trip budget needs validation"
    )

    execution_groups: list[
        list[Literal[
            "destination_research",
            "flight_search",
            "hotel_search",
            "itinerary_generation",
            "budget_validation"
        ]]
    ] = Field(
        description=(
            "Ordered groups of tasks. Tasks in the same group "
            "can execute in parallel. Groups execute sequentially."
        )
    )

    planning_notes: list[str] = Field(
        default_factory=list,
        description="Important planning constraints and considerations"
    )
