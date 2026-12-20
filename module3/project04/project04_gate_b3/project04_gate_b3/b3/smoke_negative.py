"""Private VPC smoke validates TLS hostname and unauthorized-access denial."""
import os
import ssl
import httpx

def main():
    root = os.environ.get("BANK_READ_CA_PEM", "")
    url = os.environ.get("PRIVATE_MCP_URL", "")
    if not root or not url.startswith("https://mcp-auth.seir-b3.internal:"):
        raise SystemExit("Private TLS smoke configuration missing")
    context = ssl.create_default_context(cadata=root)
    with httpx.Client(verify=context, follow_redirects=False, trust_env=False, timeout=10) as client:
        for headers in ({"content-type":"application/json"},
                        {"content-type":"application/json","authorization":"Bearer invalid.jwt.token"}):
            response = client.post(url, json={"jsonrpc":"2.0","id":1,"method":"tools/list"}, headers=headers)
            if response.status_code != 401:
                raise SystemExit(f"Unexpected unauthenticated response: {response.status_code}")
    print("B3_NEGATIVE_SMOKE_OK: TLS chain and invalid-token rejection verified")

if __name__ == "__main__":
    main()
