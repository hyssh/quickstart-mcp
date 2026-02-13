"""MCP server for the Azure OpenAI integration demo."""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Azure Demo Tools")

notes: dict[str, str] = {}


@mcp.tool()
def get_weather(city: str) -> str:
    """Get the current weather for a city.

    Args:
        city: Name of the city (e.g., Seattle, New York, London, Tokyo)
    """
    weather_data = {
        "Seattle": "☁️ Cloudy, 52°F / 11°C, Humidity: 78%",
        "New York": "🌤️ Partly sunny, 65°F / 18°C, Humidity: 55%",
        "London": "🌧️ Rainy, 48°F / 9°C, Humidity: 90%",
        "Tokyo": "☀️ Sunny, 72°F / 22°C, Humidity: 45%",
        "Sydney": "⛅ Partly cloudy, 78°F / 26°C, Humidity: 60%",
    }
    return weather_data.get(
        city, f"🌡️ Weather data not available for '{city}'. Available: {', '.join(weather_data.keys())}"
    )


@mcp.tool()
def add_note(name: str, content: str) -> str:
    """Save a note with a given name and content.

    Args:
        name: Short identifier for the note
        content: The note content to save
    """
    notes[name] = content
    return f"✅ Note '{name}' saved."


@mcp.tool()
def get_notes() -> str:
    """Retrieve all saved notes."""
    if not notes:
        return "📭 No notes saved yet."
    return "\n".join(f"📝 {k}: {v}" for k, v in notes.items())


if __name__ == "__main__":
    mcp.run()
