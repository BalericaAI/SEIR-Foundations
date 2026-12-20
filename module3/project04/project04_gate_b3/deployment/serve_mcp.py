"""Gate A4: private Streamable HTTP MCP, never publicly exposed."""
import logging
import os
from gateway.server import mcp

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    if os.getenv('A4_PRIVATE_ONLY') != 'yes':
        raise SystemExit('A4_PRIVATE_ONLY=yes required; use only with private ECS security groups')
    mcp.run(transport='streamable-http', host='0.0.0.0', port=8000,
            stateless_http=True, json_response=True)
