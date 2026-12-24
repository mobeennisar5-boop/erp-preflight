import asyncio

from mcp import Client

from server import mcp


async def main():
    async with Client(mcp) as client:
        result = await client.call_tool("find_duplicates", {})
        print(result.content[0].text)


asyncio.run(main())