"""Gate A4: private Streamable HTTP MCP, never publicly exposed."""
import logging
import os
from gateway.server import mcp

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    # httpx logs each request line ("HTTP Request: GET <url> ..."), which would
    # leak the account-bearing bank URL (/internal/v1/accounts/<id>) into logs.
    # The structured AuditEvent (account hashed) is the intended record instead.
    logging.getLogger('httpx').setLevel(logging.WARNING)
    if os.getenv('A4_PRIVATE_ONLY') != 'yes':
        raise SystemExit('A4_PRIVATE_ONLY=yes required; use only with private ECS security groups')
    mcp.run(transport='streamable-http', host='0.0.0.0', port=8000,
            stateless_http=True, json_response=True)
