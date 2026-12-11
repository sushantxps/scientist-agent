"""The ideal tester: how good could an experiment be?

The agent's solve rate says whether it found the rule. It does not say whether
each experiment was a good one. This file gives a yardstick for that.

The idea
--------
Fix a FAMILY of candidate rules (rules.py builds one for each seed triple).
At any moment some of them are still ALIVE: they agree with every answer seen
so far. A test triple splits the alive rules into two groups:

    yes group = alive rules that say the triple fits
    no group  = alive rules that say it does not

Whatever the answer is, one of the two groups is ruled out. So the best test
is the one that splits the alive rules most evenly.

Example with 4 alive rules:

    triple          yes  no   what you learn
    (10, 12, 14)     4    0   nothing: every rule agrees, no rule can be ruled out
    (3, 3, 3)        1    3   a little
    (1, 2, 50)       2    2   the most: half of the rules go, whatever the answer

Bits
----
We measure a test in bits. A perfect half and half split is worth 1 bit.
A split where every rule agrees is worth 0 bits. To single out one rule from
N rules you need about log2(N) bits, for example 5.3 bits for 40 rules, so in
the worst case no tester of any kind can be sure of the rule in fewer than 6 tests.

What this is and is not
-----------------------
The ideal tester KNOWS the family. The LLM agent does not: it has to think of
the candidate rules by itself. So the ideal tester is an upper bound, not a
fair opponent. A test that is worth 0 bits inside the family may still rule
out an idea the agent had that is outside the family.
"""

import math

import numpy as np

from rules import FAMILIES
from safe_eval import CHECK_TRIPLES


def bits(yes: int, no: int) -> float:
    """How much a test with this split is expected to teach, in bits.

    bits(2, 2) = 1.0     half and half: the best possible
    bits(1, 3) = 0.81
    bits(4, 0) = 0.0     everyone agrees: nothing can be learned
    """
    if yes == 0 or no == 0:
        return 0.0
    p = yes / (yes + no)                       # share of alive rules that say yes
    return -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


class Family:
    """A list of candidate rules, plus a table of what each rule says about each triple."""

    def __init__(self, rules):
        self.rules = rules
        # table[i][k] is True when rule i says check triple k fits.
        # Built once so that best_test does not have to rerun every rule.
        self.table = np.array([[r.fn(*t) for t in CHECK_TRIPLES] for r in rules])
        self._best = {}                        # remembers answers of best_test

    def everything(self) -> list[int]:
        """At the start every rule is alive. Rules are referred to by their position."""
        return list(range(len(self.rules)))

    def split(self, alive: list[int], triple) -> tuple[int, int]:
        """How many alive rules say yes, and how many say no, to this triple."""
        yes = sum(self.rules[i].fn(*triple) for i in alive)
        return yes, len(alive) - yes

    def after(self, alive: list[int], triple, fits: bool) -> list[int]:
        """The rules still alive once we know whether the triple fits."""
        return [i for i in alive if self.rules[i].fn(*triple) == fits]

    def best_test(self, alive: list[int]):
        """The check triple that splits the alive rules most evenly.

        Returns (triple, yes, no).
        """
        key = tuple(alive)
        if key not in self._best:
            yes = self.table[alive].sum(axis=0)        # for every triple: alive rules that say yes
            no = len(alive) - yes
            score = np.minimum(yes, no)                # rules this test is SURE to rule out
            k = int(score.argmax())                    # the triple with the highest score
            self._best[key] = (CHECK_TRIPLES[k], int(yes[k]), int(no[k]))
        return self._best[key]


_families = {}


def get_family(name: str) -> Family:
    """The Family object for "classic" or "fresh" (built on first use)."""
    if name not in _families:
        _families[name] = Family(FAMILIES[name])
    return _families[name]


def play_ideal(family: Family, true_rule) -> list:
    """Let the ideal tester play alone. Returns the triples it tested.

    It always runs the most even split, and stops when one rule is left.
    """
    alive, tests = family.everything(), []
    while len(alive) > 1:
        triple, _, _ = family.best_test(alive)
        tests.append(triple)
        alive = family.after(alive, triple, true_rule(*triple))
    return tests


def score_game(game: dict) -> dict:
    """Score every test the agent ran in one saved game against the ideal tester.

    We replay the game. Before each test we know which family rules are alive,
    so we can ask two questions:
        how many bits was the agent's test worth?
        how many bits was the best available test worth at that same moment?
    Tests made after only one rule is left are not scored: nothing is left to learn.
    """
    family = get_family(game.get("family", "classic"))
    alive = family.everything()
    agent_bits, best_bits = [], []

    for test in game["tests"]:
        if len(alive) <= 1:
            break
        triple = tuple(test["triple"])
        mine = bits(*family.split(alive, triple))
        _, yes, no = family.best_test(alive)
        agent_bits.append(mine)
        best_bits.append(max(mine, bits(yes, no)))     # the agent may test triples outside the check list
        alive = family.after(alive, triple, test["fits"])

    n = len(agent_bits)
    return {
        "tests_scored": n,
        "agent_bits_per_test": sum(agent_bits) / n if n else float("nan"),
        "best_bits_per_test": sum(best_bits) / n if n else float("nan"),
        # of the information on offer, how much did the agent's tests collect?
        "efficiency": sum(agent_bits) / sum(best_bits) if n else float("nan"),
        # tests where every alive rule agreed, so no family rule could be ruled out
        "zero_bit_share": sum(b == 0 for b in agent_bits) / n if n else float("nan"),
        # family rules that still agreed with all the evidence when the agent answered
        "alive_at_end": float(len(alive)),
        "pinned_down": float(len(alive) == 1),
    }
