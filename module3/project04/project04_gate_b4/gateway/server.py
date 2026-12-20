"""Gate A2 LOCAL STDIO MCP, never a publicly listening HTTP service."""
from mcp.server import MCPServer
from gateway.backend import BankingClient
from contracts.models import ToolEnvelope

mcp = MCPServer("SEIR Synthetic Banking Read Gateway")

@mcp.tool()
def get_account_summary(account_id: int) -> ToolEnvelope:
    """Read account summary for one synthetic classroom account. No balance changes."""
    return BankingClient().get_account(account_id)

@mcp.tool()
def get_transaction_history(account_id: int, limit: int = 20, cursor: str | None = None) -> ToolEnvelope:
    """Read the newest synthetic transactions, using bounded keyset pagination."""
    return BankingClient().get_history(account_id,limit,cursor)

if __name__ == "__main__":
    mcp.run(transport="stdio")
