# Demo 1: Simple MCP Server

## What We're Building

A minimal MCP server in Python that demonstrates the three core MCP primitives: **Tools**, **Resources**, and **Prompts**.

Our demo server will be a **Weather & Notes** server that exposes:

- 🔧 **Tool:** `get_weather` — Get weather for a city (simulated)
- 🔧 **Tool:** `add_note` — Save a note
- 📄 **Resource:** `notes://list` — Read all saved notes
- 💬 **Prompt:** `summarize_notes` — Template to summarize all notes

---

## Prerequisites

```bash
pip install mcp
```

---

## The Server Code

Create `server.py`:

```python title="demos/01-simple-server/server.py" linenums="1"
"""A simple MCP server demonstrating tools, resources, and prompts."""

from mcp.server.fastmcp import FastMCP

# Initialize the MCP server
mcp = FastMCP("Weather & Notes Demo")

# ---------------------------------------------------------------------------
# In-memory storage for notes
# ---------------------------------------------------------------------------
notes: dict[str, str] = {}

# ---------------------------------------------------------------------------
# Tools — Actions the AI can take
# ---------------------------------------------------------------------------

@mcp.tool()
def get_weather(city: str) -> str:
    """Get the current weather for a city (simulated data)."""
    # In a real server, this would call a weather API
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
```

---

## Key Concepts Demonstrated

### 1. Server Initialization

```python
mcp = FastMCP("Weather & Notes Demo")
```

`FastMCP` is a high-level helper that handles all the protocol plumbing — JSON-RPC, capability negotiation, transport setup.

### 2. Defining Tools with `@mcp.tool()`

```python
@mcp.tool()
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    ...
```

- The **function name** becomes the tool name
- The **docstring** becomes the tool description (shown to the LLM)
- **Type hints** are automatically converted to JSON Schema for the input
- The **return value** is sent back as the tool result

### 3. Defining Resources with `@mcp.resource()`

```python
@mcp.resource("notes://list")
def list_notes() -> str:
    ...
```

- Resources are identified by **URI** (`notes://list`)
- They return **data** that can be attached to the LLM context
- Unlike tools, resources are typically **read by the application**, not invoked by the model

### 4. Defining Prompts with `@mcp.prompt()`

```python
@mcp.prompt()
def summarize_notes() -> str:
    ...
```

- Prompts are **templates** that return structured messages
- The user (or application) **explicitly selects** a prompt to use
- Great for standardizing common AI interactions

---

## Running the Demo

### Option 1: Test with MCP Inspector

The MCP Inspector is a web-based tool for testing MCP servers interactively:

```bash
cd demos/01-simple-server
npx @modelcontextprotocol/inspector python server.py
```

This opens a browser UI where you can:

- See all registered tools, resources, and prompts
- Call tools with custom arguments
- Read resources
- Test prompts

### Option 2: Test with the Client Script

```bash
cd demos/01-simple-server
python client.py
```

---

## The Client Code

Create `client.py` to programmatically interact with the server:

```python title="demos/01-simple-server/client.py" linenums="1"
"""A simple MCP client that connects to the demo server."""

import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    # Connect to the MCP server via stdio
    server_params = StdioServerParameters(
        command="python",
        args=["server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            # List available tools
            tools = await session.list_tools()
            print("🔧 Available Tools:")
            for tool in tools.tools:
                print(f"   - {tool.name}: {tool.description}")

            # List available resources
            resources = await session.list_resources()
            print("\n📄 Available Resources:")
            for resource in resources.resources:
                print(f"   - {resource.uri}: {resource.name}")

            # List available prompts
            prompts = await session.list_prompts()
            print("\n💬 Available Prompts:")
            for prompt in prompts.prompts:
                print(f"   - {prompt.name}: {prompt.description}")

            # Call the weather tool
            print("\n--- Calling get_weather('Seattle') ---")
            result = await session.call_tool("get_weather", {"city": "Seattle"})
            print(f"Result: {result.content[0].text}")

            # Add a note
            print("\n--- Calling add_note ---")
            result = await session.call_tool(
                "add_note",
                {"name": "meeting", "content": "Discuss MCP adoption plan"},
            )
            print(f"Result: {result.content[0].text}")

            # Read the notes resource
            print("\n--- Reading notes://list resource ---")
            result = await session.read_resource("notes://list")
            print(f"Notes: {result.contents[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Expected Output

```
🔧 Available Tools:
   - get_weather: Get the current weather for a city (simulated data).
   - add_note: Save a note with a name and content.

📄 Available Resources:
   - notes://list: List all saved notes.

💬 Available Prompts:
   - summarize_notes: Create a prompt to summarize all saved notes.

--- Calling get_weather('Seattle') ---
Result: ☁️ Cloudy, 52°F / 11°C

--- Calling add_note ---
Result: ✅ Note 'meeting' saved successfully.

--- Reading notes://list resource ---
Notes: 📝 meeting: Discuss MCP adoption plan
```

---

!!! tip "Up Next"

    Now let's connect MCP to a real LLM! Head to [**Demo 2: Azure OpenAI + MCP**](05-demo-azure-integration.md).
