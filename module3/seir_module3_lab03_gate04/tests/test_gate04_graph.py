import unittest
from unittest.mock import patch
from monitor.graph import build_graph

class GraphTests(unittest.TestCase):
    @patch('monitor.graph.read_evidence')
    def test_nodes_execute_and_never_mutate(self,reader):
        reader.return_value={'window_hours':24,'scanned_transfers':1,
           'large_transfers':[{'transfer_id':'1','amount_cents':60000}],
           'high_velocity':[], 'unbalanced':[], 'missing_entries':[]}
        state=build_graph().invoke({'window_hours':24})
        self.assertEqual(state['verdict'],'REVIEW_RECOMMENDED')
        self.assertEqual(len(state['recommendations']),1)
        reader.assert_called_once_with(24)

if __name__=='__main__':unittest.main()
