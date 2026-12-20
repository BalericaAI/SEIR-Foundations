#!/usr/bin/env bash
set -euo pipefail
: "${AWS_REGION:?}" "${CONFIRM_ACCOUNT_ID:?}" "${B3_TLS_SECRET_NAME:?}"
actual=$(aws sts get-caller-identity --query Account --output text)
[[ "$actual" == "$CONFIRM_ACCOUNT_ID" ]] || { echo 'AWS account mismatch' >&2; exit 2; }
[[ "${ACK_B3_EPHEMERAL_TLS:-}" == yes ]] || { echo 'Set ACK_B3_EPHEMERAL_TLS=yes' >&2; exit 2; }
if aws secretsmanager describe-secret --region "$AWS_REGION" --secret-id "$B3_TLS_SECRET_NAME" >/dev/null 2>&1; then
  echo 'Secret already exists, refusing overwrite' >&2; exit 2
fi
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
umask 077
openssl req -x509 -newkey rsa:3072 -nodes -days 7 -sha256 -subj /CN=SEIR-B3-LAB-CA \
  -keyout "$work/ca.key" -out "$work/ca.crt" >/dev/null 2>&1
openssl req -newkey rsa:3072 -nodes -subj /CN=bank.seir-b3.internal \
  -keyout "$work/leaf.key" -out "$work/leaf.csr" >/dev/null 2>&1
cat > "$work/extensions" <<EXT
subjectAltName=DNS:bank.seir-b3.internal
extendedKeyUsage=serverAuth
keyUsage=digitalSignature,keyEncipherment
basicConstraints=CA:FALSE
EXT
openssl x509 -req -in "$work/leaf.csr" -CA "$work/ca.crt" -CAkey "$work/ca.key" \
  -CAcreateserial -out "$work/leaf.crt" -days 7 -sha256 -extfile "$work/extensions" >/dev/null 2>&1
openssl req -newkey rsa:3072 -nodes -subj /CN=mcp-auth.seir-b3.internal \
  -keyout "$work/proxy.key" -out "$work/proxy.csr" >/dev/null 2>&1
cat > "$work/proxy_extensions" <<EXT
subjectAltName=DNS:mcp-auth.seir-b3.internal
extendedKeyUsage=serverAuth
keyUsage=digitalSignature,keyEncipherment
basicConstraints=CA:FALSE
EXT
openssl x509 -req -in "$work/proxy.csr" -CA "$work/ca.crt" -CAkey "$work/ca.key" \
  -out "$work/proxy.crt" -days 7 -sha256 -extfile "$work/proxy_extensions" >/dev/null 2>&1
openssl verify -CAfile "$work/ca.crt" "$work/leaf.crt" "$work/proxy.crt"
python3 - "$work" <<'PY'
import pathlib,json,sys
p=pathlib.Path(sys.argv[1]); fields={'ca_cert':'ca.crt','leaf_cert':'leaf.crt','leaf_key':'leaf.key','proxy_cert':'proxy.crt','proxy_key':'proxy.key'}
(p/'payload.json').write_text(json.dumps({k:(p/v).read_text() for k,v in fields.items()}))
PY
aws secretsmanager create-secret --region "$AWS_REGION" --name "$B3_TLS_SECRET_NAME" \
  --secret-string "file://$work/payload.json" --query ARN --output text
printf '%s\n' 'Classroom certificate valid 7 days. Rotate and redeploy before expiry; never use as production PKI.'
