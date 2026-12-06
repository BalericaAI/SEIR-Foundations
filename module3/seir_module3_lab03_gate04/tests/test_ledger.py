import unittest
from app.ledger import to_cents, dollars, TransferRequest
from pydantic import ValidationError

class LedgerContractTest(unittest.TestCase):
    def test_exact_cents(self):
        self.assertEqual(to_cents('12.05'), 1205)
        self.assertEqual(dollars(1205), '12.05')
    def test_reject_money_errors(self):
        for bad in ['0.00', '-1.00', '1.001', 'nan', '1e6', '1', '100000000.00']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                to_cents(bad)
    def test_transfer_schema(self):
        with self.assertRaises(ValidationError):
            TransferRequest(transfer_id='not-a-uuid', from_account=1001, to_account=1002, amount='1.00')

if __name__=='__main__': unittest.main()
