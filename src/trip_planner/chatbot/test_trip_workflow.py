
from langgraph.checkpoint.memory import InMemorySaver

from trip_planner.chatbot.trip_workflow import TripWorkflow


checkpointer = InMemorySaver()

trip_workflow = TripWorkflow(
    checkpointer=checkpointer
)

thread_id = "trip_test_001"


# First user message
response = trip_workflow.invoke(
    user_message=(
        "I want to visit Kerala for 5 days "
        "with my wife. My budget is 40000."
    ),
    thread_id=thread_id
)

print("\nAssistant:")
print(response["assistant_message"])

print("\nCollected Trip Request:")
print(response["trip_request"])


# Second user message
response = trip_workflow.invoke(
    user_message="We will start from Bangalore.",
    thread_id=thread_id
)

print("\nAssistant:")
print(response["assistant_message"])

print("\nCollected Trip Request:")
print(response["trip_request"])
