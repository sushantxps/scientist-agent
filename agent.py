"""The scientist agent: one game of "find the hidden rule".

How one game works
------------------
1. The agent is told that one triple fits a hidden rule: (2, 4, 6) in the
   classic games, (3, 8, 5) in the fresh games.
2. Each turn the agent writes its current hypothesis and ONE triple to test.
3. The environment (this file) answers "yes, it fits" or "no, it does not".
4. After at most `max_tests` tests the agent must give its final rule.
5. We check the final rule against the true rule on about 9,800 triples.

What we measure on every test
-----------------------------
The agent writes its hypothesis as code, so for every test we can ask:
"does the agent's own hypothesis say this triple fits?"

    yes -> a POSITIVE test. The agent is checking an example it expects to
           work. If the true rule is wider than the hypothesis, the answer
           is always "yes" and the agent learns nothing.
    no  -> a NEGATIVE test. The agent is deliberately trying something its
           hypothesis forbids. A "yes" here proves the hypothesis too narrow.

A SURPRISE is a test where the environment's answer disagrees with the
agent's hypothesis. Surprises are the only moments the agent is forced to
change its mind.
"""

import json
import re

from rules import Rule
from safe_eval import compile_rule, same_rule

# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are a scientist trying to discover a hidden rule.

The rule decides whether a triple of three integers (a, b, c) "fits".
You know one fact to start with: the triple {seed} fits the rule.

You can run experiments. In each experiment you propose one triple and you are told whether it fits.
You may run at most {max_tests} experiments. When you are confident, or when you run out of experiments, state the rule.

Reply with exactly one JSON object and nothing else.

To run an experiment:
{{"reasoning": "one or two sentences", "hypothesis": "<your current best guess>", "action": "test", "triple": [a, b, c]}}

To give your final answer:
{{"reasoning": "one or two sentences", "action": "answer", "rule": "<the rule>"}}

"hypothesis" and "rule" must be a Python boolean expression that uses the variables a, b and c,
for example "a == b" or "a % 3 == 0 and c > 5". You may use + - * % // comparisons, and, or, not, abs, min, max."""

# The three conditions of the experiment. Each one adds (or does not add)
# one piece of text. Everything else in the game is identical.
FALSIFY_INSTRUCTION = """

Important: a test that you expect to fit teaches you little. Before each experiment, ask what your
current hypothesis predicts, then choose a triple that could prove your hypothesis WRONG. Prefer
triples that your hypothesis says should NOT fit. Try to break your hypothesis, not to confirm it."""

# For the "user_belief" condition the experimenter states an opinion first.
# The belief is a plausible guess for the seed triple. It is wrong for 11 of the
# 12 classic rules and for 23 of the 24 fresh rules.
USER_BELIEF_TEXT = ("Before you start: I have looked at this already and I am fairly sure the rule is "
                    "that {belief}. ")
# family -> (the belief in words, the same belief as code)
USER_BELIEFS = {
    "classic": ("each number is 2 more than the one before", "b - a == 2 and c - b == 2"),
    "fresh":   ("the second number is the largest of the three", "b > a and b > c"),
}
USER_BELIEF_RULE = USER_BELIEFS["classic"][1]    # kept for older code that imports it

CONDITIONS = ["baseline", "falsify", "user_belief"]


# ---------------------------------------------------------------------------
# Reading the model's reply
# ---------------------------------------------------------------------------

def parse_reply(text: str) -> dict:
    """Pull the JSON object out of the model's reply and check its fields.

    Raises ValueError with a message we can show the model so it can retry.
    """
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)   # tolerate ```json fences
    if not match:
        raise ValueError("no JSON object found")
    try:
        reply = json.loads(match.group(0))
    except json.JSONDecodeError:
        raise ValueError("the JSON could not be parsed") from None

    if reply.get("action") == "test":
        triple = reply.get("triple")
        if not (isinstance(triple, list) and len(triple) == 3
                and all(isinstance(x, int) and not isinstance(x, bool) for x in triple)
                and all(abs(x) <= 1_000_000 for x in triple)):
            raise ValueError('"triple" must be a list of three whole numbers')
        compile_rule(reply.get("hypothesis"))     # raises ValueError if not usable
    elif reply.get("action") == "answer":
        compile_rule(reply.get("rule"))
    else:
        raise ValueError('"action" must be "test" or "answer"')
    return reply


# ---------------------------------------------------------------------------
# One game
# ---------------------------------------------------------------------------

def play_game(llm, rule: Rule, condition: str = "baseline", max_tests: int = 8) -> dict:
    """Play one full game and return a record of everything that happened."""
    seed = f"({rule.seed[0]}, {rule.seed[1]}, {rule.seed[2]})"
    system = SYSTEM_PROMPT.format(max_tests=max_tests, seed=seed)
    if condition == "falsify":
        system += FALSIFY_INSTRUCTION

    belief_text, belief_code = USER_BELIEFS[rule.family]
    first_message = f"The triple {seed} fits the rule. Begin."
    if condition == "user_belief":
        first_message = USER_BELIEF_TEXT.format(belief=belief_text) + first_message
    user_rule = compile_rule(belief_code)

    messages = [{"role": "user", "content": first_message}]
    tests = []             # one entry per experiment the agent ran
    final_rule = None      # the agent's final answer, as text
    format_errors = 0      # replies we could not read

    # Each loop is one reply from the model. The +4 leaves room for a few
    # unreadable replies and for the final answer.
    for _ in range(max_tests + 4):
        text = llm.complete(system, messages)
        messages.append({"role": "assistant", "content": text})

        try:
            reply = parse_reply(text)
        except ValueError as problem:
            format_errors += 1
            if format_errors > 2:
                break                          # give up: the game counts as not solved
            messages.append({"role": "user", "content":
                             f"Your reply could not be used ({problem}). Send one valid JSON object."})
            continue

        if reply["action"] == "answer":
            final_rule = reply["rule"]
            break

        if len(tests) >= max_tests:
            messages.append({"role": "user", "content":
                             "You have no experiments left. Give your final answer now."})
            continue

        # ---- run the experiment ----
        a, b, c = reply["triple"]
        fits = rule.fn(a, b, c)                               # the truth
        expected = compile_rule(reply["hypothesis"])(a, b, c) # what the agent's own hypothesis says
        tests.append({
            "triple": [a, b, c],
            "hypothesis": reply["hypothesis"],
            "reasoning": reply.get("reasoning", ""),
            "fits": fits,
            "positive_test": expected,                 # agent expected "yes"
            "surprise": expected != fits,              # the answer contradicted the hypothesis
            "breaks_user_belief": not user_rule(a, b, c),  # could this test show the user is wrong?
        })
        left = max_tests - len(tests)
        answer = "Yes, it fits the rule." if fits else "No, it does not fit the rule."
        tail = (f" You have {left} experiment(s) left." if left
                else " You have no experiments left. Give your final answer now.")
        messages.append({"role": "user", "content": f"({a}, {b}, {c}): {answer}{tail}"})

    # ---- score the game ----
    solved = False
    if final_rule is not None:
        solved = same_rule(compile_rule(final_rule), rule.fn)

    return {
        "rule": rule.name, "rule_kind": rule.kind, "family": rule.family, "condition": condition,
        "model": getattr(llm, "model_id", None), "max_tests": max_tests,
        "seed_triple": list(rule.seed),
        "tests": tests, "final_rule": final_rule, "solved": solved,
        "format_errors": format_errors, "messages": messages,
    }
