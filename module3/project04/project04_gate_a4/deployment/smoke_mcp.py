"""Runs as a one-off private ECS task; does not expose inbound ports."""
import asyncio
import os
from mcp import Client

async def main():
    url = os.getenv('PRIVATE_MCP_URL', '')
    if url != 'http://mcp.seir.internal:8000/mcp':
        raise SystemExit('invalid private MCP endpoint')
    async with Client(url) as client:
        result = await client.list_tools()
        names = {t.name for t in result.tools}
        assert names == {'get_account_summary', 'get_transaction_history'}, names
        account = await client.call_tool('get_account_summary', {'account_id': 1001})
        assert not account.is_error, 'account tool failed'
        history = await client.call_tool('get_transaction_history', {'account_id': 1001, 'limit': 2})
        assert not history.is_error, 'history tool failed'
        print('A4_PRIVATE_MCP_SMOKE_OK')

if __name__ == '__main__':
    asyncio.run(main())
