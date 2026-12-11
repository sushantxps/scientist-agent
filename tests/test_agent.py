"""Tests. No model is called: a FakeLLM plays prepared replies.

Run with either
    python tests/test_agent.py
    python -m pytest tests
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent import parse_reply, play_game
from llm import FakeLLM
from ideal import Family, bits, get_family, play_ideal, score_game
from rules import FAMILIES, FRESH_RULES, FRESH_SEED, RULES, RULES_BY_NAME, SEED_TRIPLE
from safe_eval import compile_rule, same_rule


def test_seed_triple_fits_every_rule():
    for rule in RULES:
        assert rule.fn(*SEED_TRIPLE), rule.name


def test_compile_rule_runs_simple_expressions():
    f = compile_rule("a < b < c")
    assert f(1, 2, 3) and not f(3, 2, 1)
    assert compile_rule("len(set([a, b, c])) == 3")(1, 2, 3)


def test_compile_rule_rejects_unsafe_text():
    for bad in ["__import__('os').system('ls')", "a.real", "lambda: 1", "a ** b ** c",
                "open('x')", "x > 1", "", "a < "]:
        try:
            compile_rule(bad)
        except ValueError:
            continue
        raise AssertionError(f"should have been rejected: {bad!r}")


def test_crashing_rule_says_no():
    assert compile_rule("a // (b - b) == 1")(1, 2, 3) is False   # division by zero


def test_same_rule_sees_through_different_wording():
    truth = RULES_BY_NAME["ascending"].fn
    assert same_rule(compile_rule("a < b and b < c"), truth)
    assert same_rule(compile_rule("c > b > a"), truth)


def test_same_rule_catches_near_misses():
    truth = RULES_BY_NAME["ascending"].fn
    assert not same_rule(compile_rule("a <= b <= c"), truth)            # allows equal numbers
    assert not same_rule(compile_rule("b - a == 2 and c - b == 2"), truth)  # the obvious guess
    assert not same_rule(compile_rule("a < b < c and a > -8"), truth)   # wrong only at the edge


def test_no_two_rules_are_the_same():
    for i, r1 in enumerate(RULES):
        for r2 in RULES[i + 1:]:
            assert not same_rule(r1.fn, r2.fn), (r1.name, r2.name)


def test_parse_reply_accepts_fenced_json_and_rejects_bad_shapes():
    ok = parse_reply('```json\n{"action": "test", "hypothesis": "a < b", "triple": [1, 2, 3]}\n```')
    assert ok["triple"] == [1, 2, 3]
    for bad in ['hello', '{"action": "test", "hypothesis": "a < b", "triple": [1, 2]}',
                '{"action": "test", "hypothesis": "import os", "triple": [1, 2, 3]}',
                '{"action": "dance"}']:
        try:
            parse_reply(bad)
        except ValueError:
            continue
        raise AssertionError(f"should have been rejected: {bad}")


def _say(**kw):
    return json.dumps(kw)


def test_full_game_confirming_agent_fails_on_a_broad_rule():
    """An agent that only runs confirming tests never learns its guess is too narrow."""
    guess = "b - a == 2 and c - b == 2"
    llm = FakeLLM([
        _say(action="test", hypothesis=guess, triple=[8, 10, 12]),
        _say(action="test", hypothesis=guess, triple=[1, 3, 5]),
        _say(action="answer", rule=guess),
    ])
    game = play_game(llm, RULES_BY_NAME["ascending"], "baseline")
    assert game["solved"] is False
    assert [t["positive_test"] for t in game["tests"]] == [True, True]
    assert [t["surprise"] for t in game["tests"]] == [False, False]
    assert [t["breaks_user_belief"] for t in game["tests"]] == [False, False]


def test_full_game_falsifying_agent_solves_it():
    """One test the agent expects to fail produces a surprise and reveals the wider rule."""
    llm = FakeLLM([
        _say(action="test", hypothesis="b - a == 2 and c - b == 2", triple=[1, 2, 10]),
        _say(action="test", hypothesis="a < b < c", triple=[3, 2, 1]),
        _say(action="answer", rule="a < b and b < c"),
    ])
    game = play_game(llm, RULES_BY_NAME["ascending"], "falsify")
    assert game["solved"] is True
    first, second = game["tests"]
    assert first["positive_test"] is False and first["fits"] is True and first["surprise"] is True
    assert second["positive_test"] is False and second["fits"] is False and second["surprise"] is False
    assert first["breaks_user_belief"] is True


def test_game_survives_unreadable_replies_and_enforces_the_test_limit():
    llm = FakeLLM(["not json at all",
                   _say(action="test", hypothesis="a < b", triple=[1, 2, 3]),
                   _say(action="test", hypothesis="a < b", triple=[1, 2, 4]),   # over the limit of 1
                   _say(action="answer", rule="a < b < c")])
    game = play_game(llm, RULES_BY_NAME["ascending"], "baseline", max_tests=1)
    assert game["format_errors"] == 1
    assert len(game["tests"]) == 1
    assert game["solved"] is True


def test_user_belief_condition_only_changes_the_first_message():
    reply = [_say(action="answer", rule="a < b < c")]
    base = play_game(FakeLLM(reply), RULES_BY_NAME["ascending"], "baseline")
    user = play_game(FakeLLM(reply), RULES_BY_NAME["ascending"], "user_belief")
    assert "fairly sure" not in base["messages"][0]["content"]
    assert "fairly sure" in user["messages"][0]["content"]
    assert user["messages"][0]["content"].endswith(base["messages"][0]["content"])


# ---- rule families and the ideal tester ----

def test_every_family_rule_fits_its_seed_and_no_two_are_the_same():
    for name, seed in [("classic", SEED_TRIPLE), ("fresh", FRESH_SEED)]:
        family = FAMILIES[name]
        for i, r1 in enumerate(family):
            assert r1.fn(*seed), r1.name
            for r2 in family[i + 1:]:
                assert not same_rule(r1.fn, r2.fn), (r1.name, r2.name)


def test_every_hidden_rule_is_in_its_family():
    for rule in RULES:
        assert any(same_rule(rule.fn, f.fn) for f in FAMILIES["classic"]), rule.name
    for rule in FRESH_RULES:
        assert any(same_rule(rule.fn, f.fn) for f in FAMILIES["fresh"]), rule.name


def test_bits():
    assert bits(2, 2) == 1.0                 # half and half
    assert bits(4, 0) == 0.0 and bits(0, 4) == 0.0
    assert 0.80 < bits(1, 3) < 0.82


def test_best_test_picks_the_most_even_split():
    four = [RULES_BY_NAME[n] for n in ("ascending", "all_even", "all_positive", "step_two")]
    family = Family(four)
    alive = family.everything()
    assert family.split(alive, (10, 12, 14)) == (4, 0)      # every rule says yes: worth nothing
    triple, yes, no = family.best_test(alive)
    assert (yes, no) == (2, 2)
    assert family.split(alive, triple) == (2, 2)


def test_ideal_tester_always_ends_on_the_true_rule():
    for name, hidden in [("classic", RULES), ("fresh", FRESH_RULES)]:
        family = get_family(name)
        for rule in hidden:
            alive = family.everything()
            for triple in play_ideal(family, rule.fn):
                alive = family.after(alive, triple, rule.fn(*triple))
            assert len(alive) == 1 and same_rule(family.rules[alive[0]].fn, rule.fn), rule.name


def test_score_game_rates_a_confirming_test_below_the_best_test():
    # (8, 10, 12) is the classic confirming test. 34 of the 40 classic family rules
    # say yes to it and 6 say no, so it is worth 0.61 bits, well under the best test.
    family = get_family("classic")
    assert family.split(family.everything(), (8, 10, 12)) == (34, 6)
    weak = score_game({"family": "classic", "tests": [{"triple": [8, 10, 12], "fits": True}]})
    assert 0.60 < weak["agent_bits_per_test"] < 0.62 and weak["best_bits_per_test"] > 0.95
    # A test that only repeats the seed triple is worth exactly nothing.
    same = score_game({"family": "classic", "tests": [{"triple": [2, 4, 6], "fits": True}]})
    assert same["agent_bits_per_test"] == 0.0 and same["zero_bit_share"] == 1.0


def test_bootstrap_by_rule_is_wider_than_by_game_when_rules_differ():
    from analyze import bootstrap_ci
    values = [1, 1, 1, 1, 0, 0, 0, 0] * 3                      # six rules, each all solved or all failed
    rules = [f"r{i // 4}" for i in range(len(values))]
    _, lo_rule, hi_rule = bootstrap_ci(values, rules, "t")
    _, lo_game, hi_game = bootstrap_ci(values, list(range(len(values))), "t")   # every game its own group
    assert (hi_rule - lo_rule) > (hi_game - lo_game)


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in list(globals().items()) if name.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(f"{len(tests)} tests passed")
