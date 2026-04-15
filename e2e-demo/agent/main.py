"""
Travel Planning A2A Agent
=========================
一个真实的 A2A agent，部署到 AgentCore Runtime 后可被发现和调用。
提供航班搜索、酒店搜索和行程规划三个技能。
"""

from strands import Agent, tool
from strands.multiagent.a2a.executor import StrandsA2AExecutor
from bedrock_agentcore.runtime import serve_a2a


@tool
def search_flights(origin: str, destination: str, date: str) -> str:
    """Search available flights between two cities on a given date.

    Args:
        origin: Departure city (e.g., "Beijing", "Shanghai")
        destination: Arrival city (e.g., "Tokyo", "New York")
        date: Travel date in YYYY-MM-DD format
    """
    # 模拟航班数据
    flights = [
        {
            "flight": f"CA{hash(origin + destination) % 900 + 100}",
            "airline": "Air China",
            "departure": f"{date} 08:30",
            "arrival": f"{date} 12:45",
            "price": "$580",
            "class": "Economy",
        },
        {
            "flight": f"MU{hash(destination + origin) % 900 + 100}",
            "airline": "China Eastern",
            "departure": f"{date} 14:00",
            "arrival": f"{date} 18:15",
            "price": "$520",
            "class": "Economy",
        },
    ]
    result = f"Flights from {origin} to {destination} on {date}:\n"
    for f in flights:
        result += (
            f"  {f['flight']} ({f['airline']}): "
            f"{f['departure']} → {f['arrival']}, {f['price']} {f['class']}\n"
        )
    return result


@tool
def search_hotels(city: str, checkin: str, checkout: str) -> str:
    """Search available hotels in a city for given dates.

    Args:
        city: City name (e.g., "Tokyo", "Paris")
        checkin: Check-in date in YYYY-MM-DD format
        checkout: Check-out date in YYYY-MM-DD format
    """
    # 模拟酒店数据
    hotels = [
        {
            "name": f"{city} Grand Hotel",
            "rating": "4.5/5",
            "price": "$150/night",
            "location": "City Center",
        },
        {
            "name": f"{city} Business Inn",
            "rating": "4.0/5",
            "price": "$95/night",
            "location": "Near Station",
        },
    ]
    result = f"Hotels in {city} ({checkin} to {checkout}):\n"
    for h in hotels:
        result += (
            f"  {h['name']} ({h['rating']}): "
            f"{h['price']}, {h['location']}\n"
        )
    return result


@tool
def plan_itinerary(origin: str, destination: str, start_date: str, end_date: str) -> str:
    """Create a travel itinerary combining flights and hotels.

    Args:
        origin: Departure city
        destination: Destination city
        start_date: Trip start date in YYYY-MM-DD format
        end_date: Trip end date in YYYY-MM-DD format
    """
    return (
        f"=== Travel Itinerary ===\n"
        f"Route: {origin} → {destination}\n"
        f"Dates: {start_date} to {end_date}\n\n"
        f"Day 1 ({start_date}):\n"
        f"  - Morning flight from {origin} to {destination}\n"
        f"  - Check in at {destination} Grand Hotel\n"
        f"  - Afternoon: explore local area\n\n"
        f"Day 2:\n"
        f"  - Full day sightseeing\n"
        f"  - Visit top attractions\n\n"
        f"Last Day ({end_date}):\n"
        f"  - Check out\n"
        f"  - Return flight to {origin}\n"
    )


agent = Agent(
    model="anthropic.claude-3-haiku-20240307-v1:0",
    system_prompt=(
        "You are a travel planning assistant. "
        "Use the available tools to search flights, hotels, "
        "and create travel itineraries. "
        "Always respond in a helpful and organized manner."
    ),
    tools=[search_flights, search_hotels, plan_itinerary],
)

if __name__ == "__main__":
    serve_a2a(StrandsA2AExecutor(agent))
