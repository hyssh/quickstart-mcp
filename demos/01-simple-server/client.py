"""A simple MCP client that connects to the demo server."""

import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server_params = StdioServerParameters(
        command="python",
        args=["server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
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
