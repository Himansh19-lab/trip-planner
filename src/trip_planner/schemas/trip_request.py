
from typing import Optional
from pydantic import BaseModel, Field


class TripRequest(BaseModel):
    destination: Optional[str] = Field(
        default=None,
        description="Destination city, region or country"
    )

    starting_location: Optional[str] = Field(
        default=None,
        description="City from which the user will start travelling"
    )

    travel_dates: Optional[str] = Field(
        default=None,
        description="Travel start and end dates, if provided"
    )

    duration_days: Optional[int] = Field(
        default=None,
        ge=1,
        description="Total number of trip days"
    )

    travelers: Optional[int] = Field(
        default=None,
        ge=1,
        description="Number of people travelling"
    )

    budget: Optional[float] = Field(
        default=None,
        ge=0,
        description="Total trip budget"
    )

    currency: Optional[str] = Field(
        default="INR",
        description="Budget currency"
    )

    interests: list[str] = Field(
        default_factory=list,
        description="Interests such as beaches, adventure, nature"
    )

    travel_style: Optional[str] = Field(
        default=None,
        description="Budget, luxury, backpacking, family, etc."
    )
