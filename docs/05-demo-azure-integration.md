# Demo 2: Azure OpenAI + MCP

## What We're Building

A complete end-to-end demo where **Azure OpenAI** uses MCP tools to answer user questions. The LLM will autonomously decide when to call MCP tools and use the results to formulate responses.

```mermaid
sequenceDiagram
    actor User
    participant Client as Python Client
    participant AOAI as Azure OpenAI
    participant MCP as MCP Server
    
    User->>Client: "What's the weather in Tokyo?"
    Client->>AOAI: Chat completion + tool definitions
    AOAI-->>Client: Call get_weather(city="Tokyo")
    Client->>MCP: tools/call get_weather
    MCP-->>Client: "☀️ Sunny, 72°F"
    Client->>AOAI: Tool result → continue
    AOAI-->>Client: "The weather in Tokyo is sunny at 72°F!"
    Client-->>User: Display response
```

---

## Prerequisites

- **Azure OpenAI** resource with a deployed GPT-4o (or similar) model
- Python 3.10+
- Environment variables configured:

```bash
# .env file in demos/02-azure-mcp/
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4o
AZURE_OPENAI_API_VERSION=2024-10-21
```

!!! note "Authentication"

    This demo uses **Azure Identity** (DefaultAzureCredential) for keyless authentication. Make sure you're logged in via `az login` or have appropriate environment credentials configured.

---

## The MCP Server

We reuse the same Weather & Notes server from Demo 1, but you could replace it with any MCP server.

```python title="demos/02-azure-mcp/server.py" linenums="1"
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
```

---

## The Client: Azure OpenAI + MCP

This is where the magic happens. The client:

1. Connects to the MCP server to discover available tools
2. Converts MCP tool schemas to OpenAI function-calling format
3. Sends user messages to Azure OpenAI with tool definitions
4. Executes tool calls via MCP when the LLM requests them
5. Returns the final response to the user

```python title="demos/02-azure-mcp/client.py" linenums="1"
"""Azure OpenAI client that uses MCP tools for function calling."""

import asyncio
import json
import os

from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import AzureOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()


def mcp_tool_to_openai_tool(tool) -> dict:
    """Convert an MCP tool definition to OpenAI function-calling format."""
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description or "",
            "parameters": tool.inputSchema,
        },
    }


async def main():
    # --- Azure OpenAI setup ---
    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(),
        "https://cognitiveservices.azure.com/.default",
    )
    aoai = AzureOpenAI(
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        azure_ad_token_provider=token_provider,
        api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21"),
    )
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")

    # --- Connect to MCP server ---
    server_params = StdioServerParameters(command="python", args=["server.py"])

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Discover MCP tools and convert to OpenAI format
            mcp_tools = await session.list_tools()
            openai_tools = [mcp_tool_to_openai_tool(t) for t in mcp_tools.tools]

            print("🔧 MCP Tools available to Azure OpenAI:")
            for t in mcp_tools.tools:
                print(f"   - {t.name}: {t.description}")

            # --- Chat loop ---
            messages = [
                {"role": "system", "content": "You are a helpful assistant with access to weather and note-taking tools. Use them when appropriate."}
            ]

            print("\n💬 Chat with Azure OpenAI + MCP (type 'quit' to exit)\n")

            while True:
                user_input = input("You: ").strip()
                if user_input.lower() in ("quit", "exit", "q"):
                    break

                messages.append({"role": "user", "content": user_input})

                # Call Azure OpenAI
                response = aoai.chat.completions.create(
                    model=deployment,
                    messages=messages,
                    tools=openai_tools,
                )

                choice = response.choices[0]

                # Handle tool calls (may be multiple)
                while choice.finish_reason == "tool_calls":
                    messages.append(choice.message)

                    for tool_call in choice.message.tool_calls:
                        fn_name = tool_call.function.name
                        fn_args = json.loads(tool_call.function.arguments)

                        print(f"   🔧 Calling MCP tool: {fn_name}({fn_args})")

                        # Execute via MCP
                        result = await session.call_tool(fn_name, fn_args)
                        tool_result = result.content[0].text

                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": tool_result,
                        })

                    # Continue the conversation with tool results
                    response = aoai.chat.completions.create(
                        model=deployment,
                        messages=messages,
                        tools=openai_tools,
                    )
                    choice = response.choices[0]

                # Display final response
                assistant_msg = choice.message.content
                messages.append({"role": "assistant", "content": assistant_msg})
                print(f"AI: {assistant_msg}\n")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## How It Works

```mermaid
graph TB
    subgraph Setup ["1️⃣ Setup Phase"]
        A["Connect to MCP Server"] --> B["Discover Tools"]
        B --> C["Convert to OpenAI Format"]
    end
    
    subgraph Loop ["2️⃣ Chat Loop"]
        D["User Message"] --> E["Send to Azure OpenAI<br/>with tool definitions"]
        E --> F{"LLM Response"}
        F -->|"tool_calls"| G["Execute via MCP"]
        G --> H["Return results to LLM"]
        H --> E
        F -->|"text"| I["Display to User"]
    end
    
    Setup --> Loop
    
    style Setup fill:#e3f2fd,color:#000
    style Loop fill:#f3e5f5,color:#000
```

### The Key Bridge: MCP → OpenAI Tool Format

The critical function is `mcp_tool_to_openai_tool()` — it converts MCP's tool schema into OpenAI's function-calling format. This bridge is what makes any MCP server work with Azure OpenAI.

```python
# MCP tool schema (what the server provides)
{
    "name": "get_weather",
    "description": "Get the current weather for a city.",
    "inputSchema": {"type": "object", "properties": {"city": {"type": "string"}}}
}

# OpenAI tool format (what Azure OpenAI expects)
{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather for a city.",
        "parameters": {"type": "object", "properties": {"city": {"type": "string"}}}
    }
}
```

---

## Running the Demo

### 1. Configure Environment

```bash
cd demos/02-azure-mcp

# Create .env file with your Azure OpenAI details
cp .env.example .env
# Edit .env with your values
```

### 2. Install Dependencies

```bash
pip install -r ../requirements.txt
```

### 3. Run the Client

```bash
python client.py
```

### Example Session

```
🔧 MCP Tools available to Azure OpenAI:
   - get_weather: Get the current weather for a city.
   - add_note: Save a note with a given name and content.
   - get_notes: Retrieve all saved notes.

💬 Chat with Azure OpenAI + MCP (type 'quit' to exit)

You: What's the weather like in Tokyo and Seattle?
   🔧 Calling MCP tool: get_weather({"city": "Tokyo"})
   🔧 Calling MCP tool: get_weather({"city": "Seattle"})
AI: Here's the weather:
   - **Tokyo**: ☀️ Sunny, 72°F / 22°C with 45% humidity
   - **Seattle**: ☁️ Cloudy, 52°F / 11°C with 78% humidity

You: Save a note called "travel" saying Tokyo looks great for a trip
   🔧 Calling MCP tool: add_note({"name": "travel", "content": "Tokyo looks great for a trip"})
AI: ✅ I've saved your note "travel" with the content about Tokyo!

You: What notes do I have?
   🔧 Calling MCP tool: get_notes({})
AI: You have one note saved:
   📝 **travel**: Tokyo looks great for a trip
```

---

## Key Takeaways

!!! success "What This Demo Shows"

    1. **Seamless Integration** — Azure OpenAI naturally discovers and uses MCP tools
    2. **LLM Autonomy** — The model decides *when* and *how* to use tools based on the conversation
    3. **Multi-tool Calls** — The LLM can call multiple tools in a single turn
    4. **Stateful Interactions** — Notes persist across the conversation via the MCP server
    5. **Simple Bridge Code** — Only ~10 lines to convert MCP tools to OpenAI format

---

!!! tip "Up Next"

    Now that you've seen MCP in action, let's explore the [**Art of the Possible**](06-art-of-possible.md) — patterns and scenarios for your organization.
