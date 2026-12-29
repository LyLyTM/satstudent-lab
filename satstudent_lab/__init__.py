"""Exact toy models around the headline numbers of arXiv:2612.41157.

Only the abstract was read. Nothing here reproduces the paper's model,
data, training, or measurements. Where the abstract does not define a
quantity (notably the exact population topographic-error definition),
the interpretation used is labelled a toy in the README.
"""
from fractions import Fraction
import math

N_RECORDS = 485
N_CLASSES = 5
GRID = 5                      # 5x5 prototype grid
FOLDS = 5
SEEDS = 2
SAT_F1 = (Fraction(818, 1000), Fraction(820, 1000))
SAT_TE = (Fraction(14, 1000), Fraction(10, 1000))
POSTHOC_TE = (Fraction(58, 1000), Fraction(62, 1000))
ENSEMBLE_F1 = (Fraction(855, 1000), Fraction(895, 1000))  # RF / XGBoost range


def mean(xs):
    return sum(xs, Fraction(0)) / len(xs)


def rounding_count_candidates(rate, n=N_RECORDS):
    """Integer counts k with k/n rounding (half-up, 3 dp) to `rate`.

    Toy interpretation: the reported rate is a share of the n records.
    """
    half = Fraction(1, 2000)
    lo, hi = (rate - half) * n, (rate + half) * n
    return [k for k in range(n + 1) if lo <= k < hi]


def mcnemar_chi2_range(k_a, k_b, n=N_RECORDS):
    """Range of McNemar chi^2 compatible with paired marginals k_a, k_b.

    Discordant pairs (b, c) satisfy b - c = k_a - k_b and
    |k_a - k_b| <= b + c <= min(k_a + k_b, 2n - k_a - k_b), same parity.
    chi^2 = (b - c)^2 / (b + c) is decreasing in b + c.
    """
    diff = abs(k_a - k_b)
    if diff == 0:
        return (Fraction(0), Fraction(0))
    s_max = min(k_a + k_b, 2 * n - k_a - k_b)
    if (s_max - diff) % 2:
        s_max -= 1
    return (Fraction(diff * diff, s_max), Fraction(diff * diff, diff))


def wilson(k, n, z=1.959963984540054):
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (centre - half, centre + half)


def worst_class_lower_bound(macro_f1, n_classes=N_CLASSES):
    """Smallest possible per-class F1 given the macro mean (others <= 1)."""
    return max(Fraction(0), n_classes * macro_f1 - (n_classes - 1))


def majority_macro_f1(prevalence, n_classes=N_CLASSES):
    """Macro-F1 of always predicting one class with the given prevalence."""
    return (2 * prevalence / (1 + prevalence)) / n_classes


def uniform_random_macro_f1(prevalences):
    """Expected per-class F1 (plug-in) of uniform random guessing."""
    q = Fraction(1, len(prevalences))
    return mean([2 * p * q / (p + q) for p in prevalences])


def fold_sizes(n=N_RECORDS, folds=FOLDS):
    """(test, train) sizes when n divides evenly; exact here (485 = 5*97)."""
    assert n % folds == 0
    return (n // folds, n - n // folds)


def records_per_prototype(n=N_RECORDS, grid=GRID):
    return Fraction(n, grid * grid)


def expected_empty_cells(n=N_RECORDS, grid=GRID):
    cells = grid * grid
    return cells * (1 - 1 / cells) ** n


def two_seed_sample_sd(a, b):
    return abs(float(a - b)) / math.sqrt(2)


def utility(f1, te, lam):
    """Toy trade-off score F1 - lambda * TE (lambda = price of topology)."""
    return f1 - lam * te


def breakeven_ensemble_te(ensemble_f1, lam):
    """Ensemble TE above which SAT (mean F1/TE) wins the toy utility."""
    return (ensemble_f1 - mean(SAT_F1)) / lam + mean(SAT_TE)


def census_macro_grid(threshold=Fraction(819, 1000), step=5):
    """Grid: four classes at x%, fifth at y%; count macro >= threshold."""
    hits = total = 0
    for x in range(0, 101, step):
        for y in range(0, 101, step):
            total += 1
            if Fraction(4 * x + y, 500) >= threshold:
                hits += 1
    return (hits, total)


def census_utility(lams=(1, 2, 3, 5, 10, 20)):
    """For each lambda, breakeven ensemble TE at both ends of its F1 range."""
    return [(lam, breakeven_ensemble_te(ENSEMBLE_F1[0], lam),
             breakeven_ensemble_te(ENSEMBLE_F1[1], lam)) for lam in lams]
