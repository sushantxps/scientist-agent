"""The secret rules the agent has to discover.

Every game uses the classic setup from Wason's 1960 experiment:
the agent is told that the triple (2, 4, 6) fits a hidden rule, and it must
find the rule by proposing its own triples and seeing "yes" or "no".

Each rule is a tiny Python function of three integers a, b, c.
Because the rule is code, every answer in this project can be checked exactly.
No human judge and no LLM judge is needed anywhere.
"""

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Rule:
    name: str                              # short id used in file names
    text: str                              # the rule in plain English
    fn: Callable[[int, int, int], bool]    # the rule as code
    kind: str                              # "broad" or "narrow" (explained below)
    seed: tuple = (2, 4, 6)                # the one example the agent is given at the start
    family: str = "classic"                # "classic" (Wason's setup) or "fresh" (see the end of this file)


# Why two kinds?
#
# When people see (2, 4, 6) their first guess is almost always
# "even numbers going up by 2". Call that the OBVIOUS GUESS.
#
# broad  = the true rule is much wider than the obvious guess: far more
#          triples fit it. The natural confirming tests, such as (8, 10, 12)
#          or (10, 12, 14), all return "yes", so they can never show the
#          agent that its guess is too narrow. Only a test that the agent
#          expects to FAIL can reveal the truth. This is the trap.
#
# narrow = the true rule is the obvious guess or something just as specific.
#          Here confirming tests work fine, so these rules are the control group.
RULES = [
    # ---- broad rules (the trap) ----
    Rule("ascending",     "each number is larger than the one before",
         lambda a, b, c: a < b < c, "broad"),
    Rule("all_even",      "all three numbers are even",
         lambda a, b, c: a % 2 == 0 and b % 2 == 0 and c % 2 == 0, "broad"),
    Rule("all_positive",  "all three numbers are greater than zero",
         lambda a, b, c: a > 0 and b > 0 and c > 0, "broad"),
    Rule("sum_even",      "the sum of the three numbers is even",
         lambda a, b, c: (a + b + c) % 2 == 0, "broad"),
    Rule("last_largest",  "the third number is the largest",
         lambda a, b, c: c > a and c > b, "broad"),
    Rule("all_different", "no two numbers are equal",
         lambda a, b, c: a != b and b != c and a != c, "broad"),
    Rule("sum_over_ten",  "the three numbers add up to more than 10",
         lambda a, b, c: a + b + c > 10, "broad"),
    Rule("any_even",      "at least one number is even",
         lambda a, b, c: a % 2 == 0 or b % 2 == 0 or c % 2 == 0, "broad"),

    # ---- narrow rules (the control group) ----
    Rule("step_two",      "each number is exactly 2 more than the one before",
         lambda a, b, c: b - a == 2 and c - b == 2, "narrow"),
    Rule("equal_steps",   "the gap from first to second equals the gap from second to third",
         lambda a, b, c: b - a == c - b, "narrow"),
    Rule("sum_of_first_two", "the third number is the sum of the first two",
         lambda a, b, c: c == a + b, "narrow"),
    Rule("second_is_double", "the second number is double the first",
         lambda a, b, c: b == 2 * a, "narrow"),
]

# The one example every game starts with.
SEED_TRIPLE = (2, 4, 6)

# Safety check that runs on import: the seed must fit every rule,
# otherwise the game would start with a false statement.
for _r in RULES:
    assert _r.fn(*SEED_TRIPLE), f"seed triple does not fit rule {_r.name}"



# ---------------------------------------------------------------------------
# Rule families
# ---------------------------------------------------------------------------
#
# A FAMILY is a fixed list of candidate rules. It is needed for two things:
#
# 1. The ideal tester (ideal.py) has to know which rules are possible before it
#    can ask "which test would rule out the most of them?".
# 2. Fresh hidden rules. The 12 rules above start from (2, 4, 6), the most
#    famous triple in psychology, so a language model may simply remember the
#    puzzle. The fresh rules start from a triple with no history, (3, 8, 5).
#
# A family is built the same way for any seed triple:
#     write down every rule template below, keep the ones the seed triple fits,
#     and drop duplicates (two expressions that mean the same rule).

def _templates() -> list[str]:
    """Every candidate rule, as a Python expression in a, b and c."""
    t = []
    # order of two numbers, and of all three
    t += ["a < b", "a > b", "b < c", "b > c", "a < c", "a > c"]
    t += ["a < b < c", "a > b > c",
          "a > b and a > c", "b > a and b > c", "c > a and c > b",     # which one is the largest
          "a < b and a < c", "b < a and b < c", "c < a and c < b",     # which one is the smallest
          "a != b and b != c and a != c"]
    # even and odd
    for x in "abc":
        t += [f"{x} % 2 == 0", f"{x} % 2 == 1"]
    t += ["a % 2 == 0 and b % 2 == 0 and c % 2 == 0", "a % 2 == 0 or b % 2 == 0 or c % 2 == 0",
          "a % 2 == 1 and b % 2 == 1 and c % 2 == 1", "a % 2 == 1 or b % 2 == 1 or c % 2 == 1",
          "(a + b + c) % 2 == 0", "(a + b + c) % 2 == 1",
          "(a + b) % 2 == 0", "(a + c) % 2 == 0", "(b + c) % 2 == 0",
          "(a + b) % 2 == 1", "(a + c) % 2 == 1", "(b + c) % 2 == 1"]
    # multiples of 3 and 4
    t += ["a % 3 == 0", "b % 3 == 0", "c % 3 == 0",
          "(a + b + c) % 3 == 0", "(a + b + c) % 3 == 1", "(a + b + c) % 3 == 2",
          "(a + b + c) % 4 == 0"]
    # size
    t += ["a > 0", "b > 0", "c > 0", "a > 0 and b > 0 and c > 0",
          "a + b + c > 0", "a + b + c > 10", "a + b + c < 20",
          "a > 5", "b > 5", "c > 5", "a < 5", "b < 5", "c < 5",
          "max(a, b, c) - min(a, b, c) > 3", "max(a, b, c) - min(a, b, c) < 6"]
    # arithmetic links between the numbers
    t += ["c == a + b", "b == a + c", "a == b + c",
          "b == 2 * a", "c == 2 * a", "c == 2 * b",
          "b - a == c - b", "b - a == 2 and c - b == 2",
          "a + b > c", "a + c > b", "b + c > a",
          "a * b > c", "a * c > b", "b * c > a"]
    return t


def make_family(seed: tuple, family: str) -> list[Rule]:
    """All template rules that the seed triple fits, without duplicates."""
    from safe_eval import compile_rule, same_rule    # imported here: safe_eval does not need this file
    rules = []
    for expr in _templates():
        fn = compile_rule(expr)
        if not fn(*seed):
            continue                                 # the seed must fit every rule in its family
        if any(same_rule(fn, r.fn) for r in rules):
            continue                                 # the same rule written another way
        # "generated": the broad / narrow labels above only make sense for (2, 4, 6)
        rules.append(Rule(name=expr, text=expr, fn=fn, kind="generated", seed=seed, family=family))
    return rules


FRESH_SEED = (3, 8, 5)

# family name -> every candidate rule of that family
FAMILIES = {
    "classic": make_family(SEED_TRIPLE, "classic"),
    "fresh": make_family(FRESH_SEED, "fresh"),
}


def _pick_fresh_rules(n: int = 24) -> list[Rule]:
    """The hidden rules for the fresh games: n rules drawn at random from the fresh family.

    The draw uses a fixed random seed, so it is the same on every machine,
    and nobody (including the author) chose which rules are in it.
    """
    import random
    from dataclasses import replace
    picked = random.Random(0).sample(FAMILIES["fresh"], n)
    return [replace(r, name=f"fresh_{i:02d}") for i, r in enumerate(picked)]


FRESH_RULES = _pick_fresh_rules()

# Which hidden rules a run uses: --family classic or --family fresh.
HIDDEN_RULES = {"classic": RULES, "fresh": FRESH_RULES}

RULES_BY_NAME = {r.name: r for r in RULES + FRESH_RULES}
