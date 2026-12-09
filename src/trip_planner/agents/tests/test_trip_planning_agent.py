
from trip_planner.agents.trip_planning_agent import (
    TripPlanningAgent
)

trip_request = {
    "destination": "Kerala",
    "starting_location": "Bangalore",
    "duration_days": 5,
    "travelers": 2,
    "budget": 40000,
    "currency": "INR",
    "interests": [
        "nature",
        "beaches",
        "adventure"
    ],
    "travel_dates": None,
    "travel_style": "budget"
}

agent = TripPlanningAgent()

strategy = agent.create_plan(trip_request)

print("\nPlanning Strategy:")
print(strategy.model_dump_json(indent=2))
