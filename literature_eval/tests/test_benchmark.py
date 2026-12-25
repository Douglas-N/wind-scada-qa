import unittest
from benchmark import abstain, baseline, convert, evaluate, input_for, load, retrieve

class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.chunks, self.cases = load('corpus'), load('benchmark')
        self.case = self.cases[0]
        self.answer = baseline(input_for(self.case), self.chunks)

    def test_dataset_integrity(self):
        self.assertEqual(len(self.cases), 30)
        self.assertEqual(len({q['id'] for q in self.cases}), 30)
        self.assertEqual(len({c['id'] for c in self.chunks}), len(self.chunks))
        for q in self.cases:
            if q['expected_status'] == 'reported':
                c = next(c for c in self.chunks if c['id'] == q['evidence_chunk'])
                self.assertEqual(q['entity'], c['entity'])
                self.assertIn(q['evidence_hint'], c['text'])

    def test_exact_value(self):
        self.assertTrue(evaluate(self.case, self.answer, self.chunks)['strict_pass'])

    def test_wrong_value(self):
        self.assertFalse(evaluate(self.case, dict(self.answer, value=50), self.chunks)['numeric'])

    def test_conversions(self):
        self.assertEqual(convert(15, 'MW', 'kW'), 15000)
        self.assertAlmostEqual(convert(10.59, 'm/s', 'km/h'), 38.124)
        self.assertFalse(evaluate(self.case, dict(self.answer, unit='m'), self.chunks)['compatible_unit'])
        self.assertFalse(evaluate(self.case, dict(self.answer, value=float('nan')), self.chunks)['numeric'])

    def test_wrong_turbine(self):
        self.assertFalse(evaluate(self.case, dict(self.answer, entity='IEA 15-MW'), self.chunks)['strict_pass'])

    def test_unsupported_evidence(self):
        for fake in ['5 MW', 'rated power is 15 MW', 'made up quotation']:
            self.assertFalse(evaluate(self.case, dict(self.answer, evidence=fake), self.chunks)['evidence'])
        self.assertFalse(evaluate(self.case, self.answer, self.chunks[1:])['evidence'])

    def test_abstention(self):
        q = self.cases[-1]
        ans = abstain(input_for(q))
        self.assertTrue(evaluate(q, ans, self.chunks)['strict_pass'])
        self.assertFalse(evaluate(q, dict(ans, value=7.56, unit='rpm'), self.chunks)['strict_pass'])
        self.assertFalse(evaluate(q, {}, self.chunks)['strict_pass'])

    def test_gold_not_in_model_input(self):
        self.assertNotIn('expected_value', input_for(self.case))
        self.assertNotIn('evidence_hint', input_for(self.case))
        self.assertNotIn('evidence_chunk', input_for(self.case))

    def test_retrieval(self):
        context = retrieve(input_for(self.case), self.chunks, 2)
        self.assertEqual(len(context), 2)
        self.assertTrue(evaluate(self.case, self.answer, context)['retrieval_hit'])

if __name__ == '__main__':
    unittest.main()
