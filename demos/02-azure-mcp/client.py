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

                response = aoai.chat.completions.create(
                    model=deployment,
                    messages=messages,
                    tools=openai_tools,
                )

                choice = response.choices[0]

                while choice.finish_reason == "tool_calls":
                    messages.append(choice.message)

                    for tool_call in choice.message.tool_calls:
                        fn_name = tool_call.function.name
                        fn_args = json.loads(tool_call.function.arguments)

                        print(f"   🔧 Calling MCP tool: {fn_name}({fn_args})")

                        result = await session.call_tool(fn_name, fn_args)
                        tool_result = result.content[0].text

                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": tool_result,
                        })

                    response = aoai.chat.completions.create(
                        model=deployment,
                        messages=messages,
                        tools=openai_tools,
                    )
                    choice = response.choices[0]

                assistant_msg = choice.message.content
                messages.append({"role": "assistant", "content": assistant_msg})
                print(f"AI: {assistant_msg}\n")


if __name__ == "__main__":
    asyncio.run(main())
