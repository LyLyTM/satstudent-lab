import unittest
from fractions import Fraction as F

from satstudent_lab import (
    ENSEMBLE_F1, POSTHOC_TE, SAT_F1, SAT_TE,
    breakeven_ensemble_te, census_macro_grid, census_utility,
    expected_empty_cells, fold_sizes, majority_macro_f1, mean,
    mcnemar_chi2_range, records_per_prototype, rounding_count_candidates,
    two_seed_sample_sd, uniform_random_macro_f1, utility, wilson,
    worst_class_lower_bound,
)


class TestHeadlines(unittest.TestCase):
    def test_means(self):
        self.assertEqual(mean(SAT_F1), F(819, 1000))
        self.assertEqual(mean(SAT_TE), F(3, 250))       # 0.012
        self.assertEqual(mean(POSTHOC_TE), F(3, 50))    # 0.060

    def test_te_ratio_is_five(self):
        self.assertEqual(mean(POSTHOC_TE) / mean(SAT_TE), 5)
        self.assertEqual(1 - mean(SAT_TE) / mean(POSTHOC_TE), F(4, 5))

    def test_seed_te_ratios(self):
        self.assertEqual(POSTHOC_TE[0] / SAT_TE[0], F(29, 7))
        self.assertEqual(POSTHOC_TE[1] / SAT_TE[1], F(31, 5))

    def test_ensemble_gap(self):
        self.assertEqual(ENSEMBLE_F1[0] - mean(SAT_F1), F(9, 250))   # 0.036
        self.assertEqual(ENSEMBLE_F1[1] - mean(SAT_F1), F(19, 250))  # 0.076

    def test_ensemble_closes_headroom(self):
        head = 1 - mean(SAT_F1)
        self.assertAlmostEqual(float((ENSEMBLE_F1[0] - mean(SAT_F1)) / head),
                               0.1989, places=3)
        self.assertAlmostEqual(float((ENSEMBLE_F1[1] - mean(SAT_F1)) / head),
                               0.4199, places=3)

    def test_seed_spread(self):
        self.assertEqual(SAT_F1[1] - SAT_F1[0], F(1, 500))
        self.assertAlmostEqual(two_seed_sample_sd(*SAT_F1), 0.001414, places=5)
        self.assertAlmostEqual(two_seed_sample_sd(*SAT_TE), 0.002828, places=5)


class TestToyCounts(unittest.TestCase):
    def test_te_rounding_locks_counts(self):
        self.assertEqual(rounding_count_candidates(SAT_TE[0]), [7])
        self.assertEqual(rounding_count_candidates(SAT_TE[1]), [5])
        self.assertEqual(rounding_count_candidates(POSTHOC_TE[0]), [28])
        self.assertEqual(rounding_count_candidates(POSTHOC_TE[1]), [30])

    def test_pooled_toy_counts(self):
        self.assertEqual(7 + 5, 12)
        self.assertEqual(28 + 30, 58)
        self.assertEqual(F(58, 12), F(29, 6))

    def test_mcnemar_seed1(self):
        lo, hi = mcnemar_chi2_range(28, 7)
        self.assertEqual((lo, hi), (F(63, 5), F(21)))  # 12.6 .. 21

    def test_mcnemar_seed2(self):
        lo, hi = mcnemar_chi2_range(30, 5)
        self.assertEqual((lo, hi), (F(125, 7), F(25)))  # ~17.86 .. 25

    def test_mcnemar_always_significant(self):
        # chi2 > 10.83 is p < 0.001 for 1 dof; both seeds clear it always.
        for a, b in [(28, 7), (30, 5)]:
            self.assertGreater(mcnemar_chi2_range(a, b)[0], F(1083, 100))

    def test_wilson_pooled_toy_disjoint(self):
        sat = wilson(12, 970)
        post = wilson(58, 970)
        self.assertLess(sat[1], post[0])
        self.assertAlmostEqual(sat[0], 0.00709, places=4)
        self.assertAlmostEqual(post[1], 0.07652, places=4)


class TestMacroF1(unittest.TestCase):
    def test_worst_class_bound(self):
        self.assertEqual(worst_class_lower_bound(mean(SAT_F1)), F(19, 200))
        self.assertEqual(worst_class_lower_bound(F(4, 5)), 0)

    def test_one_dead_class_caps_macro(self):
        self.assertLess(F(4, 5), SAT_F1[0])  # 0.800 < 0.818

    def test_majority_baseline(self):
        self.assertEqual(majority_macro_f1(F(1, 5)), F(1, 15))
        self.assertEqual(majority_macro_f1(F(1, 2)), F(2, 15))

    def test_uniform_random_balanced(self):
        self.assertEqual(uniform_random_macro_f1([F(1, 5)] * 5), F(1, 5))

    def test_census_macro_grid(self):
        self.assertEqual(census_macro_grid(), (55, 441))


class TestDesign(unittest.TestCase):
    def test_fold_sizes(self):
        self.assertEqual(fold_sizes(), (97, 388))
        self.assertEqual(485, 5 * 97)

    def test_records_per_prototype(self):
        self.assertEqual(records_per_prototype(), F(97, 5))  # 19.4

    def test_empty_cells_negligible_if_uniform(self):
        self.assertLess(expected_empty_cells(), 1e-6)

    def test_utility_breakeven(self):
        self.assertEqual(breakeven_ensemble_te(ENSEMBLE_F1[0], 1), F(6, 125))
        self.assertEqual(breakeven_ensemble_te(ENSEMBLE_F1[1], 1), F(11, 125))
        self.assertEqual(breakeven_ensemble_te(ENSEMBLE_F1[0], 5), F(12, 625))

    def test_sat_utility_at_lambda(self):
        self.assertEqual(utility(mean(SAT_F1), mean(SAT_TE), 5), F(759, 1000))

    def test_census_utility_monotone(self):
        rows = census_utility()
        lows = [r[1] for r in rows]
        self.assertEqual(lows, sorted(lows, reverse=True))


if __name__ == "__main__":
    unittest.main()
