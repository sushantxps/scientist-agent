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

RULES_BY_NAME = {r.name: r for r in RULES}
