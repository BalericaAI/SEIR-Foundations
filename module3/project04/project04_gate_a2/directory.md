# Gate A2 Directory Map

- `gateway/server.py` — MCP SDK v2 stdio tool registry.
- `gateway/backend.py` — private Banking FastAPI client, not a database driver.
- `bank_read/app.py` — separately hosted, token-protected, read-only banking API.
- `bank_read/cursor.py` — signed account-bound keyset cursor.
- `contracts/models.py` — shared strict Pydantic v2 input and output contracts.
- `tests/` — gateway, schema and private banking API tests.
- `architecture_a1_reference.md` — approved prior gate architecture.
- `README.md` — student setup and acceptance criteria.
