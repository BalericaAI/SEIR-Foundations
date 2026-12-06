import os
import unittest
from unittest.mock import patch
from monitor.reader import read_evidence

class ReaderTests(unittest.TestCase):
    def test_requires_separate_role_and_no_fallback(self):
        with patch.dict(os.environ,{'MONITOR_DB_HOST':'localhost','MONITOR_DB_NAME':'seir_lab03',
              'MONITOR_DB_USER':'seir_app','MONITOR_DB_PASSWORD':'x'},clear=True):
            with self.assertRaises(RuntimeError):read_evidence()
    def test_invalid_window_fails(self):
        with self.assertRaises(ValueError):read_evidence(0)

if __name__=='__main__':unittest.main()
