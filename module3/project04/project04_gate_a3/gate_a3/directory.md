# Gate A3 — directory

- `contracts/models.py`: Gate A2 Pydantic banking tool schemas
- `contracts/audit.py`: A3 typed audit schema and UUID utilities
- `gateway/server.py`: MCP stdio tool registration (unchanged)
- `gateway/backend.py`: A3 correlated authenticated HTTP adapter and safe errors
- `bank_read/app.py`: A3 correlation/audit middleware and protected GET routes
- `bank_read/cursor.py`: account-bound signed pagination
- `bank_read/sql/grant_readonly.sql`: read-only PostgreSQL role policy
- `tests/test_a3_audit.py`: new A3 tests
- `tests/test_*.py`: inherited Gate A2 tests
- `README.md`, `INSTRUCTOR.md`: student and instructor runbooks
