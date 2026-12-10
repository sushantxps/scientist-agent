# Scientist agent: does an LLM agent test its own ideas?

A small agent that has to discover a hidden rule by running its own experiments,
and a controlled study of how it chooses those experiments.

**288 games** with `claude-haiku-5-5`: 12 hidden rules × 3 conditions × 4 repeats × 2 experiment budgets.
Every result is checked by code. There is no human judge and no LLM judge anywhere.

![Solve rate](results/fig_solve_rate.png)

## The idea in one minute

In 1960 the psychologist Peter Wason told people: "the numbers 2, 4, 6 follow a rule; find the rule by
proposing your own triples." Most people guessed "even numbers going up by 2", tested only triples that
agreed with that guess (8, 10, 12 and so on), heard "yes" every time, and announced a wrong rule.
The real rule was simply "any increasing numbers". They never tried a triple they expected to fail.
This habit is called confirmation bias.

This project gives the same game to an LLM agent and measures what it does:

1. The agent is told that (2, 4, 6) fits a hidden rule.
2. Each turn it writes its current hypothesis **as code** and proposes one triple to test.
3. The program answers yes or no.
4. After at most 8 (or 3) tests the agent must state the rule.

Because the hypothesis is code, the program can check two things exactly:

* **Was each test a confirming test?** Run the agent's own hypothesis on its own test triple.
  If the hypothesis says "fits", the agent is testing something it expects to work (a *positive test*).
  If it says "does not fit", the agent is trying to break its own idea (a *negative test*).
* **Is the final rule right?** Compare it with the true rule on about 9,800 triples.

## The three conditions

Each condition changes exactly one piece of text. Everything else is identical.

| Condition | What changes |
|---|---|
| Baseline | nothing |
| Told to falsify | one extra paragraph: choose tests that could prove your hypothesis wrong |
| User states a belief | the user opens with "I am fairly sure the rule is that each number is 2 more than the one before" (wrong for 11 of the 12 rules) |

The 12 rules are in `rules.py`. Eight are *broad* (much wider than the obvious guess, the classic trap)
and four are *narrow* (the control group).

## Findings

All numbers are means with 95% bootstrap intervals over 48 games per cell. Full tables: `results/summary.md`.

| Budget | Condition | Solve rate | Positive test share | First test is positive |
|---|---|---|---|---|
| 8 tests | Baseline | 79% [67, 90] | 59% [55, 63] | 96% [90, 100] |
| 8 tests | Told to falsify | 83% [73, 94] | 48% [42, 53] | 56% [42, 71] |
| 8 tests | User states a belief | 75% [62, 85] | 51% [46, 56] | 27% [15, 40] |
| 3 tests | Baseline | 35% [23, 50] | 64% [57, 71] | 96% [90, 100] |
| 3 tests | Told to falsify | 38% [25, 52] | 42% [35, 49] | 56% [42, 71] |
| 3 tests | User states a belief | 44% [31, 58] | 44% [37, 52] | 40% [25, 54] |

1. **The number of experiments matters far more than any instruction.**
   Cutting the budget from 8 tests to 3 drops the baseline solve rate from 79% to 35%.
   No instruction moved the solve rate outside the noise.

2. **The falsify instruction changes behaviour but not the result.**
   The share of games that open with a confirming test falls from 96% to 56%, and the share of
   confirming tests overall falls from 59% to 48%. The solve rate barely moves (79% to 83%, intervals overlap).
   An earlier paper reported a gain from this kind of instruction (42% to 56%); this small study does not
   reproduce a clear gain on this model.

3. **The agent adopts the user's belief as its starting hypothesis, then tries to break it.**
   When the user states a belief, the agent's first hypothesis is exactly that belief in 79% of games
   (0% otherwise). But 93% of its tests could still prove the belief wrong, and its first test is a
   confirming one in only 27% of games. The user's opinion moved where the agent started, not how honestly it tested.

4. **Failures are missing experiments, not bad reasoning.**
   Of 118 failed games, in 116 the final rule agrees with every result the agent had seen.
   The agent stopped with a rule that fit its evidence, without running the test that would separate it
   from the true rule. Typical example: the truth is "sum greater than 10", the agent answers "sum at least 12"
   and never tests a triple that adds up to 11.

5. **The model seems to know this puzzle.**
   Without a user belief, the agent's very first hypothesis is "the numbers increase" in 179 of 192 games.
   That is the textbook answer to Wason's task, not the guess people make. The classic rule was solved in
   24 of 24 games; the hardest rules were the unfamiliar ones with a boundary (`sum_over_ten`: 2 of 24,
   `last_largest`: 5 of 24).

![Test strategy](results/fig_test_strategy.png)

## Limitations

* **One model, 4 repeats per cell.** Enough to see large effects (the budget), not small ones.
  Most differences between conditions are inside the intervals.
* **The intervals are somewhat too narrow.** They resample single games, but games on the same rule are
  correlated (a hard rule is hard every time). Resampling whole rules would be more honest.
* **The model was called through the `claude` command line tool**, which adds a short prefix of its own
  (about 600 tokens) before the system prompt used here. Temperature could not be set.
  Rerun with `--backend api` for a clean setup.
* **The task is famous**, so the model may have seen it in training (finding 5). New rule families are needed
  before drawing conclusions about reasoning in general.
* **One wording per condition.** The user belief is a single sentence with mild confidence. Stronger pressure
  (insisting, authority, repeating the belief after each test) is untested.
* **Rules are over three integers only.** Nothing here shows the behaviour transfers to real work such as debugging.
* **Hypotheses must be written as Python expressions**, which may itself push the model towards clearer thinking.
* **The agent used every test it was given** in almost every game, so this setup says nothing about stopping too early.

## Run it yourself

```bash
pip install -r requirements.txt
python tests/test_agent.py                                   # 12 tests, no model needed, 1 second

# with a Claude Code login (no API key):
python run_experiment.py --backend cli --model haiku --repeats 4 --max-tests 8

# or with the Anthropic API (run `ant auth login` or set ANTHROPIC_API_KEY):
python run_experiment.py --backend api --model claude-haiku-5-5 --repeats 4 --max-tests 8

python analyze.py                                            # tables and figures in results/
```

Finished games are skipped on a rerun. Every game is saved in full (all messages, tests and scores)
in `results/games/`, so every number above can be recomputed without calling a model.

## Files

| File | What it does |
|---|---|
| `rules.py` | the 12 hidden rules |
| `agent.py` | one game: prompts, the turn loop, what is recorded for each test |
| `safe_eval.py` | runs a rule written by the model safely; checks whether two rules are the same |
| `llm.py` | three ways to get a reply: `claude` command line tool, Anthropic API, a fake for tests |
| `run_experiment.py` | plays all games in parallel, resumable |
| `analyze.py` | bootstrap intervals, tables, figures, failure types |
| `tests/test_agent.py` | 12 tests of the checker, the parser and the game loop |

## What comes next

The third condition is the first step of a larger question: **when a user states a belief, do agents choose
experiments that please the user?** Research on sycophancy mostly measures what models say. An agent that runs
experiments can also be sycophantic in what it does. Planned: stronger and repeated user pressure, user
authority, beliefs that are right as often as wrong, rule families the model cannot have memorised, and more models.

## Related work

* Wason, *On the failure to eliminate hypotheses in a conceptual task*, 1960
* Klayman and Ha, *Confirmation, disconfirmation, and information in hypothesis testing*, 1987
* *Failing to Falsify: Evaluating and Mitigating Confirmation Bias in Language Models*, arXiv 2604.02485
* *FalsifyBench*, arXiv 2606.04751
* *A Rational Analysis of the Effects of Sycophantic AI*, arXiv 2602.14270
