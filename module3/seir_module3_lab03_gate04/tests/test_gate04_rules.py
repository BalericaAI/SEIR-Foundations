import unittest
from monitor.core import analyze,supervisor,report

class RuleTests(unittest.TestCase):
    def test_no_findings(self):
        f=analyze({'large_transfers':[],'high_velocity':[], 'unbalanced':[], 'missing_entries':[]})
        self.assertEqual(f,[])
        self.assertEqual(supervisor(f)[0],'NO_FINDINGS')
    def test_high_value(self):
        f=analyze({'large_transfers':[{'transfer_id':'abc','amount_cents':50000}]})
        self.assertEqual(f[0]['rule'],'HIGH_VALUE_TRANSFER')
        self.assertEqual(supervisor(f)[0],'REVIEW_RECOMMENDED')
    def test_velocity(self):
        f=analyze({'high_velocity':[{'from_account':1001,'transfer_count':5}]})
        self.assertEqual(f[0]['account_id'],1001)
    def test_invariant_escalates(self):
        f=analyze({'unbalanced':[{'transfer_id':'xyz','net_delta_cents':10,'entries':2}]})
        self.assertEqual(supervisor(f)[0],'ESCALATE_TO_HUMAN')
        self.assertEqual(supervisor(f)[1][0]['action'],'PAGE_LEDGER_OWNER')
    def test_missing_entry_escalates(self):
        f=analyze({'missing_entries':[{'transfer_id':'xyz','entries':1}]})
        self.assertEqual(f[0]['severity'],'critical')
    def test_report_never_executes_actions(self):
        r=report({'window_hours':24,'scanned_transfers':0,'large_transfers':[], 'high_velocity':[], 'unbalanced':[], 'missing_entries':[]},'run1','2026-12-06T00:00:00Z')
        self.assertEqual(r['actions_executed'],[])

if __name__ == '__main__':unittest.main()
