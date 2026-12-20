"""B2 developer-only startup for A4 MCP; bind to localhost behind auth proxy.
Run from an environment with Gate A4 modules available on PYTHONPATH.
"""
import os
from gateway.server import mcp
if __name__ == '__main__':
    if os.environ.get('B2_LOOPBACK_ONLY')!='yes':
        raise SystemExit('B2_LOOPBACK_ONLY=yes required')
    mcp.run(transport='streamable-http',host='127.0.0.1',port=8001,
            stateless_http=True,json_response=True)
