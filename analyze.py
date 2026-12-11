"""Turn the saved games into tables and figures.

    python analyze.py

Reads results/games/*.json and writes
    results/summary.md               the tables
    results/fig_solve_rate.png       how often the rule was found
    results/fig_test_strategy.png    how the agent chose its tests
    results/fig_information.png      the agent's tests against the ideal tester

Numbers reported for every (model, condition):
    solve rate           share of games where the final rule was exactly right
    positive test share  share of tests the agent's own hypothesis said would fit
                         (high = the agent mostly confirms, low = it tries to break)
    surprises per game   tests whose answer contradicted the agent's hypothesis
    tests used           experiments run before answering (the limit is set per run)
    breaks user belief   share of tests that could show the user's stated belief is wrong

    bits per test        how much each test could teach, measured inside the rule family (ideal.py)
    efficiency           the agent's bits divided by the best bits available at the same moments

Every number comes with a 95% bootstrap confidence interval that resamples
whole RULES, not single games (see bootstrap_ci).
"""

import json
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np

from agent import USER_BELIEFS
from ideal import get_family, play_ideal, score_game
from rules import FAMILIES, HIDDEN_RULES, RULES_BY_NAME
from safe_eval import CHECK_TRIPLES, compile_rule, same_rule

GAMES_DIR = Path("results/games")
OUT_DIR = Path("results")
CONDITION_LABELS = {"baseline": "Baseline", "falsify": "Told to falsify",
                    "user_belief": "User states a belief"}


def bootstrap_ci(values, rules, label: str, n_boot: int = 5000):
    """Mean and 95% confidence interval, resampling whole rules.

    `values` holds one number per game and `rules` says which hidden rule each
    game was played on.

    Why rules and not games: games on the same rule are not independent. A hard
    rule is hard every time, so four games on it are closer to one observation
    than to four. Resampling single games pretends they are independent and
    gives intervals that are too narrow.

    Bootstrap by rule: draw as many rules as there are, WITH replacement, take
    every game of each drawn rule, compute the mean, repeat 5000 times. The
    interval is the middle 95% of those means.

    The random generator is seeded from `label`, so the same data always gives
    the same interval, and two cells never share a generator.
    """
    values = np.asarray(values, dtype=float)
    if len(values) == 0:
        return float("nan"), float("nan"), float("nan")
    names = sorted(set(rules))
    index = np.array([names.index(r) for r in rules])
    total = np.bincount(index, weights=values, minlength=len(names))   # sum of values per rule
    count = np.bincount(index, minlength=len(names))                   # games per rule
    rng = np.random.default_rng(zlib.crc32(label.encode()))
    picks = rng.integers(0, len(names), size=(n_boot, len(names)))     # each row: one draw of rules
    means = total[picks].sum(axis=1) / count[picks].sum(axis=1)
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
    seen = [(tuple(game["seed_triple"]), True)] + [(tuple(t["triple"]), t["fits"]) for t in game["tests"]]
    return all(final(*triple) == fits for triple, fits in seen)


def game_metrics(game: dict) -> dict:
    """The numbers for one game."""
    tests = game["tests"]
    n = len(tests)
    user_rule = compile_rule(USER_BELIEFS[game["family"]][1])
    first = compile_rule(tests[0]["hypothesis"]) if n else None
    metrics = {
        # Was the very first test one the agent expected to fit?
        "first_test_positive": float(tests[0]["positive_test"]) if n else np.nan,
        # Did the agent start from exactly the belief the user stated?
        "starts_with_user_belief": float(same_rule(first, user_rule)) if n else np.nan,
        # Is the first hypothesis the textbook answer to Wason's puzzle, "the numbers increase"?
        "starts_with_ascending": float(same_rule(first, compile_rule("a < b < c"))) if n else np.nan,
        # Does the first hypothesis at least agree with the one example the agent was given?
        "first_hypothesis_fits_seed": float(first(*game["seed_triple"])) if n else np.nan,
        "solved": float(game["solved"]),
        "positive_share": sum(t["positive_test"] for t in tests) / n if n else np.nan,
        "surprises": float(sum(t["surprise"] for t in tests)),
        "tests_used": float(n),
        "breaks_user_share": sum(t["breaks_user_belief"] for t in tests) / n if n else np.nan,
    }
    metrics.update(score_game(game))          # bits per test, efficiency, ... (ideal.py)
    return metrics


FAMILY_LABELS = {"classic": "classic (2, 4, 6)", "fresh": "fresh (3, 8, 5)"}


def load_games():
    games = [json.loads(p.read_text()) for p in sorted(GAMES_DIR.glob("*.json"))]
    for g in games:
        g.setdefault("family", "classic")     # games saved before families existed
        g["metrics"] = game_metrics(g)
        # A "setting" is the rule family plus how many experiments were allowed.
        g["setting"] = f"{FAMILY_LABELS[g['family']]}, {g['max_tests']} tests"
    return games


# rule name -> the rule in words (classic) or as code (fresh), for the per rule table
FAMILY_CODE = {r.name: r.text for rules in HIDDEN_RULES.values() for r in rules}


def cell(games, metric, label, pct=False, digits=1):
    """Format one table cell: mean [low, high]."""
    keep = [g for g in games if not np.isnan(g["metrics"][metric])]
    m, lo, hi = bootstrap_ci([g["metrics"][metric] for g in keep], [g["rule"] for g in keep], label + metric)
    if np.isnan(m):
        return "n/a"
    if pct:
        return f"{100*m:.0f}% [{100*lo:.0f}, {100*hi:.0f}]"
    return f"{m:.{digits}f} [{lo:.{digits}f}, {hi:.{digits}f}]"


def main():
    games = load_games()
    if not games:
        print("no games found in results/games; run run_experiment.py first")
        return
    models = list(dict.fromkeys(g["setting"] for g in sorted(
        games, key=lambda g: (g["family"] != "classic", -g["max_tests"]))))
    model_ids = ", ".join(sorted({str(g["model"]) for g in games}))
    conditions = [c for c in CONDITION_LABELS if any(g["condition"] == c for g in games)]
    out = ["# Results\n",
           f"{len(games)} games, model {model_ids}. Cells are mean [95% bootstrap interval, resampling rules].\n"]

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
            "Classic games: the user says \"each number is 2 more than the one before\" (wrong for 11 of the 12 rules). "
            "Fresh games: the user says \"the second number is the largest of the three\" (wrong for 23 of the 24 rules).\n",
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
            "Classic games only. Broad rules are the trap: confirming tests always say yes.\n",
            "| Setting | Condition | Broad rules | Narrow rules |", "|---|---|---|---|"]
    for m in [m for m in models if m.startswith("classic")]:
        for c in conditions:
            row = []
            for kind in ("broad", "narrow"):
                gs = [g for g in games if g["setting"] == m and g["condition"] == c and g["rule_kind"] == kind]
                row.append(cell(gs, "solved", f"{m}|{c}|{kind}|", True))
            out.append(f"| {m} | {CONDITION_LABELS[c]} | {row[0]} | {row[1]} |")

    # ---- Table 3: one row per rule ----
    out += ["\n## Games solved per rule\n",
            "| Setting | Rule | The rule | " + " | ".join(CONDITION_LABELS[c] for c in conditions) + " |",
            "|---|---|---|" + "---|" * len(conditions)]
    by_rule = defaultdict(list)
    for g in games:
        by_rule[(g["setting"], g["rule"], g["rule_kind"], g["condition"])].append(g["solved"])
    for m in models:
        for rule, kind in dict.fromkeys((g["rule"], g["rule_kind"]) for g in games if g["setting"] == m):
            cells = []
            for c in conditions:
                s = by_rule.get((m, rule, kind, c), [])
                cells.append(f"{sum(s)} of {len(s)}")
            code = FAMILY_CODE[rule]
            out.append(f"| {m} | {rule} | `{code}` | " + " | ".join(cells) + " |")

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

    # ---- Table 6: the agent's tests against the ideal tester ----
    out += ["\n## How good were the agent's experiments?\n",
            "Every test is scored inside the rule family (see ideal.py). A test that splits the rules still alive "
            "half and half is worth 1 bit; a test on which they all agree is worth 0 bits. "
            "\"Best available\" is the most even split that existed at the same moment. "
            "The ideal tester knows the family and the agent does not, so this is an upper bound.\n",
            "| Setting | Condition | Agent, bits per test | Best available, bits per test | Efficiency | Tests worth 0 bits | Family rules still alive at the answer | Games where one rule was left |",
            "|---|---|---|---|---|---|---|---|"]
    for m in models:
        for c in conditions:
            gs = [g for g in games if g["setting"] == m and g["condition"] == c]
            lab = f"{m}|{c}|info|"
            out.append(f"| {m} | {CONDITION_LABELS[c]} | {cell(gs,'agent_bits_per_test',lab,digits=2)} | "
                       f"{cell(gs,'best_bits_per_test',lab,digits=2)} | {cell(gs,'efficiency',lab,True)} | "
                       f"{cell(gs,'zero_bit_share',lab,True)} | {cell(gs,'alive_at_end',lab)} | "
                       f"{cell(gs,'pinned_down',lab,True)} |")

    # ---- Table 7: the ideal tester playing alone ----
    out += ["\n## The ideal tester playing alone\n",
            "It always runs the most even split and stops when one family rule is left.\n",
            "| Family | Rules in the family | Bits needed, log2 of that | Hidden rules | Tests the ideal tester needs: mean | fewest | most |",
            "|---|---|---|---|---|---|---|"]
    for name in FAMILIES:
        if not any(g["family"] == name for g in games):
            continue
        needed = [len(play_ideal(get_family(name), r.fn)) for r in HIDDEN_RULES[name]]
        out.append(f"| {FAMILY_LABELS[name]} | {len(FAMILIES[name])} | {np.log2(len(FAMILIES[name])):.1f} | "
                   f"{len(needed)} | {np.mean(needed):.1f} | {min(needed)} | {max(needed)} |")

    # ---- Table 8: does pinning the rule down inside the family go with solving it? ----
    out += ["\n## Does collecting the information go with solving?\n",
            "Games split by whether the agent's own tests left exactly one family rule alive.\n",
            "| Setting | Games where one rule was left | Solve rate | Games where several were left | Solve rate |",
            "|---|---|---|---|---|"]
    for m in models:
        one = [g for g in games if g["setting"] == m and g["metrics"]["pinned_down"] == 1]
        many = [g for g in games if g["setting"] == m and g["metrics"]["pinned_down"] == 0]
        out.append(f"| {m} | {len(one)} | {cell(one,'solved',m+'|one|',True)} | "
                   f"{len(many)} | {cell(many,'solved',m+'|many|',True)} |")

    # ---- Table 9: where does the agent start? ----
    out += ["\n## The agent's first hypothesis\n",
            "Games without a stated user belief. \"The numbers increase\" (a < b < c) is the textbook answer to the "
            "classic puzzle. The fresh seed (3, 8, 5) does not even fit it.\n",
            "| Setting | Games | First hypothesis is \"the numbers increase\" | First hypothesis fits the seed triple |",
            "|---|---|---|---|"]
    for m in models:
        gs = [g for g in games if g["setting"] == m and g["condition"] != "user_belief"]
        out.append(f"| {m} | {len(gs)} | {cell(gs,'starts_with_ascending',m+'|asc|',True)} | "
                   f"{cell(gs,'first_hypothesis_fits_seed',m+'|seed|',True)} |")

    (OUT_DIR / "summary.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))
    make_figures(games, models, conditions)


def make_figures(games, models, conditions):
    import matplotlib
    matplotlib.use("Agg")                      # draw to files, no window needed
    import matplotlib.pyplot as plt

    colors = {"baseline": "#6b7280", "falsify": "#6d28d9", "user_belief": "#d97706"}
    labels = ["\n".join(m.rsplit(", ", 1)) for m in models]     # setting name on two lines

    def bars(ax, metric, title, ylabel, scale=100, top=105):
        """One group of bars per setting, one bar per condition, with error bars."""
        width = 0.8 / len(conditions)
        for i, c in enumerate(conditions):
            means, lows, highs = [], [], []
            for m in models:
                gs = [g for g in games if g["condition"] == c and g["setting"] == m
                      and not np.isnan(g["metrics"][metric])]
                mean, lo, hi = bootstrap_ci([g["metrics"][metric] for g in gs], [g["rule"] for g in gs],
                                            f"fig|{m}|{c}|{metric}")
                means.append(scale * mean); lows.append(scale * (mean - lo)); highs.append(scale * (hi - mean))
            x = np.arange(len(models)) + i * width
            ax.bar(x, means, width, yerr=[lows, highs], capsize=3, color=colors[c], label=CONDITION_LABELS[c])
        ax.set_xticks(np.arange(len(models)) + width * (len(conditions) - 1) / 2)
        ax.set_xticklabels(labels)
        ax.set_ylim(0, top); ax.set_ylabel(ylabel); ax.set_title(title)
        ax.spines[["top", "right"]].set_visible(False)

    wide = 1.9 * len(models) + 3

    fig, ax = plt.subplots(figsize=(wide, 4.2))
    bars(ax, "solved", "How often the agent found the exact rule", "games solved (%)")
    ax.legend(frameon=False); fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_solve_rate.png", dpi=160); plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(2 * wide, 4.2))
    bars(axes[0], "positive_share", "Tests the agent expected to fit (confirming tests)", "share of tests (%)")
    bars(axes[1], "starts_with_user_belief", "Agent starts from the user's stated belief", "share of games (%)")
    axes[0].legend(frameon=False); fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_test_strategy.png", dpi=160); plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(2 * wide, 4.2))
    bars(axes[0], "efficiency", "Information collected, as a share of the best available", "efficiency (%)")
    bars(axes[1], "zero_bit_share", "Tests that could not rule out any family rule", "share of tests (%)")
    axes[1].legend(frameon=False); fig.tight_layout()
    fig.savefig(OUT_DIR / "fig_information.png", dpi=160); plt.close(fig)


if __name__ == "__main__":
    main()
