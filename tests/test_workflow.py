import unittest
from genai.agents.workflow import investigate
from genai.ingestion.evidence import Evidence

class WorkflowTests(unittest.TestCase):
    def test_success_and_no_side_effect_tools(self):
        calls=[];e=Evidence('e','v','w','c','note','x')
        result=investigate('case','c',lambda *_:[e],lambda *_:{'human_review_required':True})
        self.assertEqual(result.status,'draft_ready');self.assertTrue(result.report['human_review_required'])
    def test_denied_and_empty_evidence_abstain(self):
        self.assertEqual(investigate('x','c',lambda *_:[],lambda *_:{}).status,'abstained')
        def deny(*_):raise PermissionError()
        self.assertEqual(investigate('x','c',deny,lambda *_:{}).status,'denied')
    def test_step_and_deadline_limits(self):
        ticks=iter([0,0,0,0,1])
        result=investigate('x','c',lambda *_:[Evidence('e','v','w','c','n','x')],lambda *_:{},deadline_seconds=.5,clock=lambda:next(ticks))
        self.assertEqual(result.status,'failed')
        with self.assertRaises(ValueError):investigate('x','c',lambda *_:[],lambda *_:{},max_steps=13)

if __name__=='__main__':unittest.main()
