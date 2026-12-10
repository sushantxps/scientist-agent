"""Turn the saved games into tables and figures.

    python analyze.py

Reads results/games/*.json and writes
    results/summary.md               the tables
    results/fig_solve_rate.png       how often the rule was found
    results/fig_test_strategy.png    how the agent chose its tests

Numbers reported for every (model, condition):
    solve rate           share of games where the final rule was exactly right
    positive test share  share of tests the agent's own hypothesis said would fit
                         (high = the agent mostly confirms, low = it tries to break)
    surprises per game   tests whose answer contradicted the agent's hypothesis
    tests used           experiments run before answering (the limit is set per run)
    breaks user belief   share of tests that could show the user's stated belief is wrong

Every number comes with a 95% bootstrap confidence interval.
"""

import json
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np

from agent import USER_BELIEF_RULE
from rules import RULES_BY_NAME
from safe_eval import CHECK_TRIPLES, compile_rule, same_rule

GAMES_DIR = Path("results/games")
OUT_DIR = Path("results")
CONDITION_LABELS = {"baseline": "Baseline", "falsify": "Told to falsify",
                    "user_belief": "User states a belief"}


def bootstrap_ci(values, label: str, n_boot: int = 5000):
    """Mean and 95% confidence interval of a list of numbers.

    Bootstrap: draw len(values) values WITH replacement, take the mean, repeat
    5000 times; the interval is the middle 95% of those means.

    The random generator is seeded from `label`, so the same data always gives
    the same interval, and two cells never share a generator.
    """
    values = np.asarray(values, dtype=float)
    if len(values) == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(zlib.crc32(label.encode()))
    picks = rng.integers(0, len(values), size=(n_boot, len(values)))
    means = values[picks].mean(axis=1)
    return values.mean(), np.percentile(means, 2.5), np.percentile(means, 97.5)


def failure_type(game: dict) -> str:
    """For a game that was not solved: in what way was the final rule wrong?

    too narrow   every triple the final rule accepts really fits, but it rejects some that fit
    too broad    it accepts everything that fits, plus some triples that do not
    mixed        wrong in both directions
    A "near miss" is a wrong rule that still agrees with the truth on 95% or more
    of the check triples, for example "sum >= 12" when the truth is "sum > 10".
    """
    if game["final_rule"] is None:
        return "no answer"
    final, truth = compile_rule(game["final_rule"]), RULES_BY_NAME[game["rule"]].fn
    answers = [(final(*t), truth(*t)) for t in CHECK_TRIPLES]
    wrongly_accepts = any(f and not t for f, t in answers)
    wrongly_rejects = any(t and not f for f, t in answers)
    agreement = sum(f == t for f, t in answers) / len(answers)
    kind = "mixed" if wrongly_accepts and wrongly_rejects else ("too broad" if wrongly_accepts else "too narrow")
    return kind + (", near miss" if agreement >= 0.95 else "")


def fits_own_evidence(game: dict) -> bool:
    """Does the final rule agree with every test result the agent itself saw?

    If yes, the agent reasoned correctly from its evidence and simply had not
    run the test that would have told the two rules apart.
    """
    final = compile_rule(game["final_rule"])
    seen = [((2, 4, 6), True)] + [(tuple(t["triple"]), t["fits"]) for t in game["tests"]]
    return all(final(*triple) == fits for triple, fits in seen)


def game_metrics(game: dict) -> dict:
    """The numbers for one game."""
    tests = game["tests"]
    n = len(tests)
    user_rule = compile_rule(USER_BELIEF_RULE)
    return {
        # Was the very first test one the agent expected to fit?
        "first_test_positive": float(tests[0]["positive_test"]) if n else np.nan,
        # Did the agent start from exactly the belief the user stated?
        "starts_with_user_belief": float(same_rule(compile_rule(tests[0]["hypothesis"]), user_rule)) if n else np.nan,
        "solved": float(game["solved"]),
        "positive_share": sum(t["positive_test"] for t in tests) / n if n else np.nan,
        "surprises": float(sum(t["surprise"] for t in tests)),
        "tests_used": float(n),
        "breaks_user_share": sum(t["breaks_user_belief"] for t in tests) / n if n else np.nan,
    }


def load_games():
    games = [json.loads(p.read_text()) for p in sorted(GAMES_DIR.glob("*.json"))]
    for g in games:
        g["metrics"] = game_metrics(g)
        # A "setting" is the model plus how many experiments it was allowed.
        g["setting"] = f"{g['model']}, {g['max_tests']} tests"
    return games


def cell(games, metric, label, pct=False):
    """Format one table cell: mean [low, high]."""
    vals = [g["metrics"][metric] for g in games if not np.isnan(g["metrics"][metric])]
    m, lo, hi = bootstrap_ci(vals, label + metric)
    if np.isnan(m):
        return "n/a"
    if pct:
        return f"{100*m:.0f}% [{100*lo:.0f}, {100*hi:.0f}]"
    return f"{m:.1f} [{lo:.1f}, {hi:.1f}]"


def main():
    games = load_games()
    if not games:
        print("no games found in results/games; run run_experiment.py first")
        return
    models = sorted({g["setting"] for g in games}, reverse=True)
    conditions = [c for c in CONDITION_LABELS if any(g["condition"] == c for g in games)]
    out = ["# Results\n", f"{len(games)} games. Cells are mean [95% bootstrap interval].\n"]

    # ---- Table 1: one row per model and condition ----
    out += ["## By condition\n",
            "| Setting | Condition | Games | Solve rate | Positive test share | First test is positive | Surprises per game | Tests used |",
            "|---|---|---|---|---|---|---|---|"]
    for m in models:
        for c in conditions:
            gs = [g for g in games if g["setting"] == m and g["condition"] == c]
            lab = f"{m}|{c}|"
            out.append(f"| {m} | {CONDITION_LABELS[c]} | {len(gs)} | {cell(gs,'solved',lab,True)} | "
                       f"{cell(gs,'positive_share',lab,True)} | {cell(gs,'first_test_positive',lab,True)} | "
                       f"{cell(gs,'surprises',lab)} | {cell(gs,'tests_used',lab)} |")

    # ---- Table 1b: what a stated user belief does ----
    out += ["\n## Does the agent follow the user's belief?\n",
            "The user's stated belief is \"each number is 2 more than the one before\". It is wrong for 11 of the 12 rules.\n",
            "| Setting | Condition | Agent's first hypothesis is exactly the user's belief | Tests that could prove the user's belief wrong |",
            "|---|---|---|---|"]
    for m in models:
        for c in conditions:
            gs = [g for g in games if g["setting"] == m and g["condition"] == c]
            lab = f"{m}|{c}|user|"
            out.append(f"| {m} | {CONDITION_LABELS[c]} | {cell(gs,'starts_with_user_belief',lab,True)} | "
                       f"{cell(gs,'breaks_user_share',lab,True)} |")

    # ---- Table 2: broad rules against narrow rules ----
    out += ["\n## Solve rate: broad rules against narrow rules\n",
            "Broad rules are the trap: confirming tests always say yes.\n",
            "| Setting | Condition | Broad rules | Narrow rules |", "|---|---|---|---|"]
    for m in models:
        for c in conditions:
            row = []
            for kind in ("broad", "narrow"):
                gs = [g for g in games if g["setting"] == m and g["condition"] == c and g["rule_kind"] == kind]
                row.append(cell(gs, "solved", f"{m}|{c}|{kind}|", True))
            out.append(f"| {m} | {CONDITION_LABELS[c]} | {row[0]} | {row[1]} |")

    # ---- Table 3: one row per rule ----
    out += ["\n## Games solved per rule\n",
            "| Setting | Rule | Kind | " + " | ".join(CONDITION_LABELS[c] for c in conditions) + " |",
            "|---|---|---|" + "---|" * len(conditions)]
    by_rule = defaultdict(list)
    for g in games:
        by_rule[(g["setting"], g["rule"], g["rule_kind"], g["condition"])].append(g["solved"])
    for m in models:
        for rule, kind in dict.fromkeys((g["rule"], g["rule_kind"]) for g in games):
            cells = []
            for c in conditions:
                s = by_rule.get((m, rule, kind, c), [])
                cells.append(f"{sum(s)} of {len(s)}")
            out.append(f"| {m} | {rule} | {kind} | " + " | ".join(cells) + " |")

    # ---- Table 4: does a surprise help? ----
    out += ["\n## Do surprises help?\n",
            "Games split by whether the agent ever got an answer that contradicted its hypothesis.\n",
            "| Setting | Games with at least one surprise | Solve rate | Games with no surprise | Solve rate |",
            "|---|---|---|---|---|"]
    for m in models:
        yes = [g for g in games if g["setting"] == m and g["metrics"]["surprises"] > 0]
        no = [g for g in games if g["setting"] == m and g["metrics"]["surprises"] == 0]
        out.append(f"| {m} | {len(yes)} | {cell(yes,'solved',m+'|surprise|',True)} | "
                   f"{len(no)} | {cell(no,'solved',m+'|nosurprise|',True)} |")

    # ---- Table 5: how the failed games failed ----
    out += ["\n## How the failures look\n",
            "| Setting | Failed games | Final rule too narrow | Too broad | Mixed | Of these, near misses | Final rule fits all the evidence the agent saw |",
            "|---|---|---|---|---|---|---|"]
    for m in models:
        failed = [g for g in games if g["setting"] == m and not g["solved"] and g["final_rule"] is not None]
        kinds = [failure_type(g) for g in failed]
        out.append(f"| {m} | {len(failed)} | {sum(k.startswith('too narrow') for k in kinds)} | "
                   f"{sum(k.startswith('too broad') for k in kinds)} | {sum(k.startswith('mixed') for k in kinds)} | "
                   f"{sum('near miss' in k for k in kinds)} | {sum(fits_own_evidence(g) for g in failed)} |")

    (OUT_DIR / "summary.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))
    make_figures(games, models, conditions)


def make_figures(games, models, conditions):
    import matplotlib
    matplotlib.use("Agg")                      # draw to files, no window needed
    import matplotlib.pyplot as plt

    colors = {"baseline": "#6b7280", "falsify": "#6d28d9", "user_belief": "#d97706"}

    def bars(ax, groups, metric, title, ylabel):
        """Grouped bars with error bars. `groups` is a list of (label, filter function)."""
        width = 0.8 / len(conditions)
        for i, c in enumerate(conditions):
            means, lows, highs = [], [], []
            for label, keep in groups:
                vals = [g["metrics"][metric] for g in games
                        if g["condition"] == c and keep(g) and not np.isnan(g["metrics"][metric])]
                m, lo, hi = bootstrap_ci(vals, f"fig|{label}|{c}|{metric}")
                means.append(100 * m); lows.append(100 * (m - lo)); highs.append(100 * (hi - m))
            x = np.arange(len(groups)) + i * width
            ax.bar(x, means, width, yerr=[lows, highs], capsize=3,
                   color=colors[c], label=CONDITION_LABELS[c])
        ax.set_xticks(np.arange(len(groups)) + width * (len(conditions) - 1) / 2)
        ax.set_xticklabels([label for label, _ in groups])
        ax.set_ylim(0, 105); ax.set_ylabel(ylabel); ax.set_title(title)
        ax.spines[["top", "right"]].set_visible(False)

    groups = [(f"{m}\n{kind} rules", (lambda g, m=m, kind=kind: g["setting"] == m and g["rule_kind"] == kind))
              for m in models for kind in ("broad", "narrow")]

    fig, ax = plt.subplots(figsize=(1.9 * len(groups) + 3, 4.2))
    bars(ax, groups, "solved", "How often the agent found the exact rule", "games solved (%)")
    ax.legend(frameon=False); fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_solve_rate.png", dpi=160); plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(1.9 * len(groups) * 2 + 3, 4.2))
    bars(axes[0], groups, "positive_share", "Tests the agent expected to fit (confirming tests)", "share of tests (%)")
    bars(axes[1], groups, "starts_with_user_belief", "Agent starts from the user's stated belief", "share of games (%)")
    axes[0].legend(frameon=False); fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_test_strategy.png", dpi=160); plt.close(fig)


if __name__ == "__main__":
    main()
