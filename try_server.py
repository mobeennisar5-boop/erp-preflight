import asyncio

from mcp import Client

from server import mcp


async def main():
    async with Client(mcp) as client:
        for tool_name in ["find_duplicates", "find_missing_fields", "match_modules"]:
            result = await client.call_tool(tool_name, {})
            print(tool_name)
            print(result.content[0].text)
            print()


asyncio.run(main())