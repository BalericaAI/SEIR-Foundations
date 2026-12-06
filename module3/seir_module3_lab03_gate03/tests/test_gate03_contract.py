"""Gate03 deterministic no-database unit tests and API contract assertions."""
import unittest
from app.ledger import TransferRequest, to_cents, dollars
from pydantic import ValidationError

class Gate03ContractTests(unittest.TestCase):
    def test_amount_integer_cents(self):
        self.assertEqual(to_cents('0.01'),1)
        self.assertEqual(to_cents('999.99'),99999)
        self.assertEqual(dollars(101),'1.01')
    def test_reject_zero_or_excess_precision(self):
        for bad in ['0.00','1.001','-1.00','1e4','01.00']:
            with self.subTest(amount=bad):
                with self.assertRaises(ValueError): to_cents(bad)
    def test_transfer_request_rejects_bad_amount(self):
        with self.assertRaises(ValidationError):
            TransferRequest(transfer_id='4b3ca9ad-82d9-4bb0-a3a0-667ba5a2f962',from_account=1001,to_account=1002,amount='0.00')
