import unittest
from coordination import Monitor, simulate
from reproduce import rows


class CoordinationTests(unittest.TestCase):
    def test_trace(self):
        m, signal, log = simulate("cycle", 4, "structural", 4)
        self.assertEqual(signal, 4)
        self.assertEqual([r[5] for r in log], [1, 1, 1, 1, 1, 2, 3])
        self.assertEqual([r[2] for r in log[:4]], ["C", "B", "C", "B"])
        self.assertEqual([r[-1] for r in log], [0]*6 + [1])
        self.assertTrue(m.finished)

    def test_terminal_conditions(self):
        m = Monitor(in_flight=1)
        self.assertFalse(m.validate("T3", "A"))
        self.assertFalse(m.validate("T2", "C"))
        self.assertFalse(m.validate("T2", "B", evidence=False))
        self.assertTrue(m.validate("T2", "B"))
        self.assertTrue(m.validate("T3", "A"))
        self.assertFalse(m.finished)
        m.in_flight = 0
        self.assertTrue(m.finished)

    def test_recovery_budget(self):
        m, _, _ = simulate("cycle", 2, "structural", 5, budget=0)
        self.assertTrue(m.escalated)
        self.assertFalse(m.finished)
        self.assertFalse(m.validate("T2", "B"))

    def test_distinguish_chain_and_silence(self):
        m, signal, _ = simulate("chain", 4, "structural", 8)
        self.assertTrue(m.finished)
        self.assertIsNone(signal)
        m, signal, _ = simulate("silence", 4, "structural", 8)
        self.assertFalse(m.finished)
        self.assertIsNone(signal)

    def test_grid(self):
        data = list(rows())
        self.assertEqual(len(data), 2304)
        for case, policy, t, h, budget, signal, recovery, escalated, done, _ in data:
            if policy == "structural":
                self.assertEqual(signal is not None, case == "cycle" and h >= max(t, 2))
            self.assertLessEqual(recovery, budget)
            self.assertFalse(done and escalated)
