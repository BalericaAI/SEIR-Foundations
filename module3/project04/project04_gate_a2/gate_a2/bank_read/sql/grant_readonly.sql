-- Instructor-controlled provisioning. Replace placeholder with a secure secret provisioning mechanism.
-- Never reuse the existing seir_app master/admin user.
-- Run as a DBA and set the monitor/read adapter role password outside Git.
CREATE ROLE seir_bank_reader LOGIN;
GRANT CONNECT ON DATABASE seir_lab03 TO seir_bank_reader;
GRANT USAGE ON SCHEMA public TO seir_bank_reader;
GRANT SELECT ON TABLE public.accounts, public.transfers TO seir_bank_reader;
-- No GRANT on ledger_entries or INSERT/UPDATE/DELETE; no ownership or CREATEROLE.
-- Apply credential securely with an instructor-approved secret provisioning script.
