
from typing import Optional

from pydantic import BaseModel, Field

from langchain_core.messages import SystemMessage, HumanMessage

from trip_planner.llm.llm_client import LLM
from trip_planner.schemas.trip_request import TripRequest


class TripRequestExtraction(BaseModel):

    destination: Optional[str] = None
    starting_location: Optional[str] = None
    travel_dates: Optional[str] = None
    duration_days: Optional[int] = Field(default=None, ge=1)
    travelers: Optional[int] = Field(default=None, ge=1)
    budget: Optional[float] = Field(default=None, ge=0)
    currency: Optional[str] = "INR"
    interests: Optional[list[str]] = None
    travel_style: Optional[str] = None


class TripUnderstandingAgent:

    def __init__(self):

        self.llm = LLM().get_model()

        self.structured_llm = self.llm.with_structured_output(
            TripRequestExtraction
        )

    def extract_requirements(
        self,
        user_message: str,
        existing_request: dict | None = None
    ) -> TripRequest:

        system_prompt = """
        You are a Trip Understanding Agent.

        Your responsibility is to extract travel requirements
        from the user's messages.

        Extract the following information when available:

        - Destination
        - Starting location
        - Travel dates
        - Duration
        - Number of travelers
        - Budget
        - Currency
        - Interests
        - Travel style

        Important rules:

        1. Never invent missing information.
        2. Use existing trip information as context.
        3. Extract new information from the latest user message.
        4. Update existing values when the user explicitly changes them.
        5. Return null for information that is unknown.
        6. Do not interpret a question or suggestion as a confirmed
           travel preference.
        7. Preserve previously collected information unless
           the user explicitly changes it.

        Return only structured information.
        """

        human_prompt = f"""
        Existing trip requirements:

        {existing_request or {}}

        Latest user message:

        {user_message}
        """

        extraction = self.structured_llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=human_prompt)
            ]
        )

        # Merge newly extracted values with existing information.
        existing = existing_request or {}

        extracted = extraction.model_dump(exclude_none=True)

        merged = {
            **existing,
            **extracted
        }

        return TripRequest(**merged)
