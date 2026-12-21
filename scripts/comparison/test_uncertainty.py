import unittest

from uncertainty import exact, holm, wilson


class Intervals(unittest.TestCase):
    def test_wilson(self):
        low, high = wilson(43, 50)
        self.assertAlmostEqual(low, 0.7381, places=4)
        self.assertAlmostEqual(high, 0.9305, places=4)
        self.assertAlmostEqual(wilson(0, 50)[0], 0)
        self.assertAlmostEqual(wilson(50, 50)[1], 1)

    def test_exact_discordance(self):
        self.assertEqual(exact(0, 0), 1)
        self.assertEqual(exact(3, 3), 1)
        self.assertEqual(exact(4, 0), 0.125)
        self.assertEqual(exact(3, 14), exact(14, 3))

    def test_holm_uses_sorted_running_max(self):
        self.assertEqual(holm([0.03, 0.01, 0.012, 0.7]), [0.06, 0.04, 0.04, 0.7])
        self.assertEqual(holm([0.9, 0.91]), [1, 1])
