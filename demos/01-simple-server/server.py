"""A simple MCP server demonstrating tools, resources, and prompts."""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Weather & Notes Demo")

notes: dict[str, str] = {}

# ---------------------------------------------------------------------------
# Tools — Actions the AI can take
# ---------------------------------------------------------------------------

@mcp.tool()
def get_weather(city: str) -> str:
    """Get the current weather for a city (simulated data)."""
    weather_data = {
        "Seattle": "☁️ Cloudy, 52°F / 11°C",
        "New York": "🌤️ Partly sunny, 65°F / 18°C",
        "London": "🌧️ Rainy, 48°F / 9°C",
        "Tokyo": "☀️ Sunny, 72°F / 22°C",
    }
    return weather_data.get(city, f"🌡️ No data for '{city}'. Try: Seattle, New York, London, Tokyo")


@mcp.tool()
def add_note(name: str, content: str) -> str:
    """Save a note with a name and content."""
    notes[name] = content
    return f"✅ Note '{name}' saved successfully."

# ---------------------------------------------------------------------------
# Resources — Data the AI can read
# ---------------------------------------------------------------------------

@mcp.resource("notes://list")
def list_notes() -> str:
    """List all saved notes."""
    if not notes:
        return "No notes saved yet."
    return "\n".join(f"📝 {name}: {content}" for name, content in notes.items())

# ---------------------------------------------------------------------------
# Prompts — Reusable interaction templates
# ---------------------------------------------------------------------------

@mcp.prompt()
def summarize_notes() -> str:
    """Create a prompt to summarize all saved notes."""
    current_notes = list_notes()
    return f"""Please summarize the following notes in a concise bullet-point format:

{current_notes}

Provide a brief summary highlighting key themes and action items."""

# ---------------------------------------------------------------------------
# Run the server
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    mcp.run()
