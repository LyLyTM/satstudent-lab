"""Print the toy-model tables behind the README (stdlib only)."""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from satstudent_lab import (  # noqa: E402
    ENSEMBLE_F1, POSTHOC_TE, SAT_F1, SAT_TE, census_macro_grid,
    census_utility, fold_sizes, majority_macro_f1, mean, mcnemar_chi2_range,
    records_per_prototype, rounding_count_candidates, wilson,
    worst_class_lower_bound,
)


def pct(x):
    return f"{100 * float(x):.2f}%"


print("== 1. Headline means over the two seeds ==")
print(f"SAT macro-F1 {SAT_F1} mean {mean(SAT_F1)}")
print(f"SAT TE {SAT_TE} mean {mean(SAT_TE)}; post-hoc TE {POSTHOC_TE} "
      f"mean {mean(POSTHOC_TE)}; ratio {mean(POSTHOC_TE) / mean(SAT_TE)}")

print("\n== 2. Toy TE counts: k/485 rounding to the reported rate ==")
for label, te in [("SAT s1", SAT_TE[0]), ("SAT s2", SAT_TE[1]),
                  ("post s1", POSTHOC_TE[0]), ("post s2", POSTHOC_TE[1])]:
    print(label, float(te), "->", rounding_count_candidates(te))

print("\n== 3. McNemar chi^2 range from toy marginals (any pairing) ==")
for a, b in [(28, 7), (30, 5)]:
    lo, hi = mcnemar_chi2_range(a, b)
    print(f"post {a} vs SAT {b}: chi2 in [{float(lo):.2f}, {float(hi):.2f}]")

print("\n== 4. Pooled toy Wilson95 (2 seeds x 485; seeds are correlated) ==")
for label, k in [("SAT", 12), ("post-hoc", 58)]:
    lo, hi = wilson(k, 970)
    print(label, f"{k}/970", f"[{lo:.4f}, {hi:.4f}]")

print("\n== 5. Ensemble F1 gap over SAT mean ==")
for f1 in ENSEMBLE_F1:
    gap = f1 - mean(SAT_F1)
    print(f"F1 {float(f1):.3f}: gap {float(gap):.3f}, closes "
          f"{pct(gap / (1 - mean(SAT_F1)))} of SAT headroom")

print("\n== 6. Macro-F1 anatomy (5 classes) ==")
print("worst-class lower bound at 0.819:", worst_class_lower_bound(mean(SAT_F1)))
print("one dead class caps macro at 0.800 < 0.818")
for p in [F(1, 5), F(3, 10), F(1, 2)]:
    print(f"majority-only macro-F1 at prevalence {p}: "
          f"{float(majority_macro_f1(p)):.4f}")
print("census grid macro>=0.819:", census_macro_grid())

print("\n== 7. Design arithmetic ==")
print("fold test/train:", fold_sizes(), "; records/prototype:",
      records_per_prototype(), float(records_per_prototype()))

print("\n== 8. Toy utility F1 - lambda*TE: breakeven ensemble TE ==")
for lam, lo, hi in census_utility():
    print(f"lambda={lam}: SAT wins if ensemble TE > {float(lo):.4f} "
          f"(F1 0.855) or > {float(hi):.4f} (F1 0.895)")
