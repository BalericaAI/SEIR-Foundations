"""API contract tests, unittest-style so `python -m unittest discover` collects them."""
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def stub(operation, *args):
    return {
        "PING": ["READY"],
        "INTEREST": ["100.00", "1100.00"],
        "LOAN": ["100.00"],
        "TRANSFER": ["APPROVED"],
    }[operation]


class ApiContractTests(unittest.TestCase):
    def test_health_does_not_depend_on_cobol(self):
        self.assertEqual(client.get("/health").status_code, 200)

    def test_ready_calls_cobol(self):
        with patch("app.main.run_cobol", side_effect=stub) as backend:
            self.assertEqual(client.get("/ready").json(), {"status": "ready"})
            backend.assert_called_once_with("PING")

    def test_interest_contract(self):
        with patch("app.main.run_cobol", side_effect=stub):
            response = client.post("/v1/interest", json={"principal": "1000.00", "annual_rate_percent": "5.00", "years": 2})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["interest"], "100.00")

    def test_loan_contract(self):
        with patch("app.main.run_cobol", side_effect=stub):
            response = client.post("/v1/loan-payment", json={"principal": "1200.00", "annual_rate_percent": "0.00", "months": 12})
            self.assertEqual(response.json()["monthly_payment"], "100.00")

    def test_transfer_never_posts_money(self):
        with patch("app.main.run_cobol", side_effect=stub):
            response = client.post("/v1/transfer/validate", json={"amount": "250.00", "available_balance": "500.00"})
            self.assertEqual(response.json(), {"decision": "APPROVED", "posted": False})

    def test_bad_amount_rejected_before_cobol(self):
        with patch("app.main.run_cobol") as backend:
            response = client.post("/v1/interest", json={"principal": "1.234", "annual_rate_percent": "5", "years": 2})
            self.assertEqual(response.status_code, 422)
            backend.assert_not_called()

    def test_negative_amount_rejected(self):
        response = client.post("/v1/transfer/validate", json={"amount": "-20", "available_balance": "50"})
        self.assertEqual(response.status_code, 422)

    def test_readiness_degrades_when_binary_missing(self):
        with patch("app.main.BINARY", "/does/not/exist/finance"):
            self.assertEqual(client.get("/health").status_code, 200)
            self.assertEqual(client.get("/ready").status_code, 503)

    def test_info_has_hostname(self):
        self.assertTrue(client.get("/v1/info").json()["hostname"])


if __name__ == "__main__":
    unittest.main()
