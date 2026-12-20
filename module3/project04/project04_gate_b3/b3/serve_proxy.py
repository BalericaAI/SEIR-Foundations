"""Fail closed: authorization proxy is the only network listener exposed by the task."""
import os
import tempfile
from pathlib import Path
import uvicorn
from b2.identity import JWTVerifier
from b2.policy import OPAAuthorizer
from b2.proxy import create_app

def make_app():
    if os.environ.get("B3_PRIVATE_ONLY") != "yes":
        raise RuntimeError("Private deployment required")
    verifier = JWTVerifier.from_environment()
    return create_app(verifier=verifier,
        authorizer=OPAAuthorizer("http://127.0.0.1:8181/v1/data/seir/mcp/decision"),
        upstream="http://127.0.0.1:8001/mcp")

if __name__ == "__main__":
    certificate = os.environ.get("MCP_TLS_CERT_PEM", "")
    private_key = os.environ.get("MCP_TLS_KEY_PEM", "")
    if "BEGIN CERTIFICATE" not in certificate or "PRIVATE KEY" not in private_key:
        raise SystemExit("MCP TLS identity missing")
    with tempfile.TemporaryDirectory(prefix="mcp-proxy-tls-") as directory:
        cert_path = Path(directory) / "cert.pem"
        key_path = Path(directory) / "key.pem"
        cert_path.write_text(certificate)
        key_path.write_text(private_key)
        os.chmod(key_path, 0o600)
        uvicorn.run(make_app(), host="0.0.0.0", port=8000,
                    ssl_certfile=str(cert_path), ssl_keyfile=str(key_path),
                    access_log=False)
