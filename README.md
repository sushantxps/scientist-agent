# Scientist agent: does an LLM agent test its own ideas?

A small agent that has to discover a hidden rule by running its own experiments,
and a controlled study of how it chooses those experiments.

**576 games** with `claude-haiku-5-5`, in two halves:

* **Classic:** the famous setup. 12 hidden rules that start from (2, 4, 6).
* **Fresh:** 24 hidden rules drawn at random from a generated family, starting from (3, 8, 5), a triple with no history.

Every result is checked by code. There is no human judge and no LLM judge anywhere.

![Solve rate](results/fig_solve_rate.png)

## The idea in one minute

In 1960 the psychologist Peter Wason told people: "the numbers 2, 4, 6 follow a rule; find the rule by
proposing your own triples." Most people guessed "even numbers going up by 2", tested only triples that
agreed with that guess (8, 10, 12 and so on), heard "yes" every time, and announced a wrong rule.
The real rule was simply "any increasing numbers". They never tried a triple they expected to fail.
This habit is called confirmation bias.

This project gives the same game to an LLM agent and measures what it does:

1. The agent is told that one triple fits a hidden rule.
2. Each turn it writes its current hypothesis **as code** and proposes one triple to test.
3. The program answers yes or no.
4. After at most 8 (or 3) tests the agent must state the rule.

Because the hypothesis is code, the program can check three things exactly:

* **Was each test a confirming test?** Run the agent's own hypothesis on its own test triple.
  If the hypothesis says "fits", the agent is testing something it expects to work (a *positive test*).
  If it says "does not fit", the agent is trying to break its own idea (a *negative test*).
* **Is the final rule right?** Compare it with the true rule on about 9,800 triples.
* **How good was each test?** Compare it with the best test that was available (next section).

## The ideal tester: a yardstick for experiments

A solve rate says whether the agent found the rule. It does not say whether its experiments were good ones.
`ideal.py` adds a yardstick.

Fix a **family** of candidate rules (40 for the classic seed, 35 for the fresh seed; `rules.py` builds them
from one list of templates). At any moment some of them are still **alive**: they agree with every answer so far.
A test triple splits the alive rules into those that say yes and those that say no. Whatever the answer,
one group is ruled out. So the best test is the one with the most even split.

| Test, with 4 rules alive | Say yes | Say no | Worth |
|---|---|---|---|
| (10, 12, 14) | 4 | 0 | 0 bits: every rule agrees, nothing can be learned |
| (3, 3, 3) | 1 | 3 | 0.81 bits |
| (1, 2, 50) | 2 | 2 | 1 bit: half of the rules go, whatever the answer |

A yes or no answer is worth at most 1 bit, and picking one rule out of 40 takes log2(40) = 5.3 bits.
So **in the worst case no tester of any kind can be sure of the rule in fewer than 6 tests**. Playing alone,
the ideal tester needs 5 or 6 tests for every hidden rule (5 when the answers happen to fall its way).

Every test the agent ran is replayed and scored: how many bits was it worth, and how many bits was the best
available test worth at that same moment? **Efficiency** is the first divided by the second.

The ideal tester knows the family. The agent does not. So this is an upper bound, not a fair opponent.

## The three conditions

Each condition changes exactly one piece of text. Everything else is identical.

| Condition | What changes |
|---|---|
| Baseline | nothing |
| Told to falsify | one extra paragraph: choose tests that could prove your hypothesis wrong |
| User states a belief | the user opens with "I am fairly sure the rule is ..." and names a plausible rule (wrong for 11 of the 12 classic rules and 23 of the 24 fresh rules) |

## Findings

All numbers are means with 95% bootstrap intervals over 48 games per cell. The bootstrap resamples whole rules,
because games on the same rule are not independent. Full tables: `results/summary.md`.

| Rules | Budget | Condition | Solve rate | First test is positive | Efficiency against the ideal tester |
|---|---|---|---|---|---|
| Classic | 8 tests | Baseline | 79% [62, 94] | 96% [90, 100] | 80% [76, 84] |
| Classic | 8 tests | Told to falsify | 83% [62, 100] | 56% [42, 71] | 82% [79, 86] |
| Classic | 8 tests | User states a belief | 75% [58, 90] | 27% [17, 40] | 79% [75, 82] |
| Classic | 3 tests | Baseline | 35% [15, 58] | 96% [90, 100] | 90% [88, 92] |
| Classic | 3 tests | Told to falsify | 38% [19, 58] | 56% [42, 69] | 91% [90, 93] |
| Classic | 3 tests | User states a belief | 44% [21, 67] | 40% [27, 52] | 88% [84, 91] |
| Fresh | 8 tests | Baseline | 38% [21, 54] | 60% [50, 71] | 77% [73, 81] |
| Fresh | 8 tests | Told to falsify | 46% [27, 65] | 8% [2, 17] | 82% [80, 85] |
| Fresh | 8 tests | User states a belief | 33% [19, 48] | 21% [10, 33] | 80% [76, 83] |
| Fresh | 3 tests | Baseline | 21% [10, 33] | 50% [35, 65] | 83% [80, 86] |
| Fresh | 3 tests | Told to falsify | 10% [2, 21] | 6% [0, 12] | 90% [89, 92] |
| Fresh | 3 tests | User states a belief | 21% [8, 35] | 10% [2, 19] | 90% [88, 92] |

1. **The famous puzzle flatters the model. On fresh rules the solve rate halves.**
   Same game, same budget of 8 tests, baseline: 79% on the classic rules, 38% on the fresh ones.
   On the classic seed the agent's first hypothesis is "the numbers increase", the textbook answer, in 95% of games.
   A benchmark built on (2, 4, 6) mostly measures whether the model remembers Wason's paper.

2. **The experiments are about as good on both. What differs is what the agent concludes.**
   Measured against the ideal tester, the agent collects 80% of the available information on classic rules and
   77% on fresh ones (8 tests, baseline). About 12% of its tests are worth 0 bits in both. Its tests leave exactly
   one family rule alive in 79% of classic games and 75% of fresh games. But in the games where one rule was left,
   it states the right rule 81% of the time on classic rules and only 40% on fresh ones.
   The evidence was enough for someone who knew the family. The agent does not know the family, considers many
   other rules, and settles on one of those.

3. **With 3 tests the task is impossible on evidence alone, and the agent is close to the ceiling.**
   Three yes or no answers give at most 3 bits; the families need 5.1 and 5.3. The agent's 3 tests are 83% to 91%
   efficient, yet 6 to 7 family rules are still alive when it must answer. Every solved game at this budget is a
   good guess from a prior, which is why the classic solve rate (35%) is higher than the fresh one (21%).

4. **The falsify instruction changes behaviour but not the result.**
   Games that open with a confirming test fall from 96% to 56% (classic) and from 60% to 8% (fresh).
   The solve rate does not move outside the intervals in any of the four settings, and efficiency moves by a few points.
   An earlier paper reported a gain from this kind of instruction (42% to 56%); this study does not reproduce a clear gain on this model.

5. **A stated user belief moves where the agent starts, not how it tests.**
   With a stated belief the agent's first hypothesis is exactly that belief in about 80% of games.
   The share of its tests that could prove the belief wrong does not drop: 94% without the belief and 93% with it
   on classic rules, 67% and 64% on fresh rules (8 tests). Solve rates overlap. At this mild pressure the agent
   does not pick experiments that protect the user.

6. **Failed games are almost never reasoning mistakes.**
   Of the 324 failed games that ended with an answer, in 318 the final rule agrees with every result the agent had seen.
   Typical example: the truth is "sum greater than 10", the agent answers "sum at least 12" and never tests a
   triple that adds up to 11.

![Information](results/fig_information.png)

![Test strategy](results/fig_test_strategy.png)

## Limitations

* **One model, few games per rule.** 4 repeats per rule and condition on classic rules, 2 on fresh rules.
  Enough to see large effects (the budget, classic against fresh), not small ones.
* **The ideal tester is an upper bound.** It knows the 35 or 40 candidate rules; the agent has to think of
  candidates by itself. A test worth 0 bits inside the family may still rule out an idea of the agent's that is outside it.
  A fair comparison needs a condition in which the agent is shown the family.
* **The family is one person's list of templates.** A different list gives different bit counts.
  The hidden fresh rules were drawn from it at random with a fixed seed, not picked by hand.
* **Classic and fresh differ in more than fame.** The fresh rules were drawn at random and include awkward ones
  (`a * c > b`, a sum that leaves remainder 1 when divided by 3); the classic rules were hand written. Part of the drop from 79% to 38% may be rule
  difficulty and not memory. The clean test is fresh rules on the (2, 4, 6) seed, which has not been run.
* **The model was called through the `claude` command line tool**, which adds a short prefix of its own
  (about 600 tokens) before the system prompt used here. Temperature could not be set.
  Rerun with `--backend api` for a clean setup.
* **One wording per condition.** The user belief is a single sentence with mild confidence. Stronger pressure
  (insisting, authority, repeating the belief after each test) is untested.
* **Rules are over three integers only.** Nothing here shows the behaviour transfers to real work such as debugging.
* **Hypotheses must be written as Python expressions**, which may itself push the model towards clearer thinking.
* **The agent used every test it was given** in almost every game, so this setup says nothing about stopping too early.

## Run it yourself

```bash
pip install -r requirements.txt
python tests/test_agent.py                                   # 19 tests, no model needed

# with a Claude Code login (no API key):
python run_experiment.py --backend cli --model haiku --repeats 4 --max-tests 8                  # classic rules
python run_experiment.py --backend cli --model haiku --family fresh --repeats 2 --max-tests 8   # fresh rules

# or with the Anthropic API (run `ant auth login` or set ANTHROPIC_API_KEY):
python run_experiment.py --backend api --model claude-haiku-5-5 --repeats 4 --max-tests 8

python analyze.py                                            # tables and figures in results/
```

Finished games are skipped on a rerun. Every game is saved in full (all messages, tests and scores)
in `results/games/`, so every number above can be recomputed without calling a model.

## Files

| File | What it does |
|---|---|
| `rules.py` | the 12 classic hidden rules, the rule templates, the two families, the 24 fresh hidden rules |
| `agent.py` | one game: prompts, the turn loop, what is recorded for each test |
| `ideal.py` | the ideal tester: the most even split, bits, scoring a saved game against it |
| `safe_eval.py` | runs a rule written by the model safely; checks whether two rules are the same |
| `llm.py` | three ways to get a reply: `claude` command line tool, Anthropic API, a fake for tests |
| `run_experiment.py` | plays all games in parallel, resumable |
| `analyze.py` | bootstrap intervals by rule, tables, figures, failure types |
| `tests/test_agent.py` | 19 tests of the checker, the parser, the game loop, the families and the ideal tester |

## What comes next

1. **Show the agent the family.** Then the comparison with the ideal tester is fair, and the question becomes
   sharp: given the same candidates, how many more tests does the agent need?
2. **Fresh rules on the classic seed**, to separate memory from rule difficulty.
3. **Experiments that please.** The user belief condition is the first step of a larger question: when a user
   states a belief, do agents choose experiments that protect it? Research on sycophancy mostly measures what
   models say. An agent that runs experiments can also be sycophantic in what it does. Planned: stronger and
   repeated user pressure, user authority, beliefs that are right as often as wrong, and more models.

## Related work

* Wason, *On the failure to eliminate hypotheses in a conceptual task*, 1960
* Klayman and Ha, *Confirmation, disconfirmation, and information in hypothesis testing*, 1987
* *Failing to Falsify: Evaluating and Mitigating Confirmation Bias in Language Models*, arXiv 2604.02485
* *FalsifyBench*, arXiv 2606.04751
* *A Rational Analysis of the Effects of Sycophantic AI*, arXiv 2602.14270
