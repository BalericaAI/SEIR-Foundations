"""Private TLS endpoint; key material injected from Secrets Manager by ECS."""
import os
import tempfile
import uvicorn
from pathlib import Path


def main():
    if os.getenv("B3_PRIVATE_ONLY") != "yes":
        raise SystemExit("B3_PRIVATE_ONLY=yes required")
    cert = os.getenv("BANK_TLS_CERT_PEM", "")
    key = os.getenv("BANK_TLS_KEY_PEM", "")
    if "BEGIN CERTIFICATE" not in cert or "PRIVATE KEY" not in key:
        raise SystemExit("TLS identity missing")
    with tempfile.TemporaryDirectory(prefix="bank-tls-") as directory:
        cert_path = Path(directory) / "cert.pem"
        key_path = Path(directory) / "key.pem"
        cert_path.write_text(cert)
        key_path.write_text(key)
        os.chmod(key_path, 0o600)
        uvicorn.run("bank_read.app:app", host="0.0.0.0", port=8765,
                    ssl_certfile=str(cert_path), ssl_keyfile=str(key_path),
                    access_log=False)

if __name__ == "__main__":
    main()
