# Results

288 games. Cells are mean [95% bootstrap interval].

## By condition

| Setting | Condition | Games | Solve rate | Positive test share | First test is positive | Surprises per game | Tests used |
|---|---|---|---|---|---|---|---|
| claude-haiku-5-5, 8 tests | Baseline | 48 | 79% [67, 90] | 59% [55, 63] | 96% [90, 100] | 2.7 [2.3, 3.1] | 8.0 [8.0, 8.0] |
| claude-haiku-5-5, 8 tests | Told to falsify | 48 | 83% [73, 94] | 48% [42, 53] | 56% [42, 71] | 2.5 [2.1, 2.9] | 8.0 [8.0, 8.0] |
| claude-haiku-5-5, 8 tests | User states a belief | 48 | 75% [62, 85] | 51% [46, 56] | 27% [15, 40] | 3.0 [2.6, 3.5] | 8.0 [7.9, 8.0] |
| claude-haiku-5-5, 3 tests | Baseline | 48 | 35% [23, 50] | 64% [57, 71] | 96% [90, 100] | 1.3 [1.0, 1.6] | 3.0 [3.0, 3.0] |
| claude-haiku-5-5, 3 tests | Told to falsify | 48 | 38% [25, 52] | 42% [35, 49] | 56% [42, 71] | 1.2 [1.0, 1.4] | 3.0 [3.0, 3.0] |
| claude-haiku-5-5, 3 tests | User states a belief | 48 | 44% [31, 58] | 44% [37, 52] | 40% [25, 54] | 1.5 [1.2, 1.8] | 3.0 [3.0, 3.0] |

## Does the agent follow the user's belief?

The user's stated belief is "each number is 2 more than the one before". It is wrong for 11 of the 12 rules.

| Setting | Condition | Agent's first hypothesis is exactly the user's belief | Tests that could prove the user's belief wrong |
|---|---|---|---|
| claude-haiku-5-5, 8 tests | Baseline | 0% [0, 0] | 94% [92, 96] |
| claude-haiku-5-5, 8 tests | Told to falsify | 0% [0, 0] | 89% [87, 92] |
| claude-haiku-5-5, 8 tests | User states a belief | 79% [67, 90] | 93% [90, 96] |
| claude-haiku-5-5, 3 tests | Baseline | 0% [0, 0] | 88% [83, 92] |
| claude-haiku-5-5, 3 tests | Told to falsify | 0% [0, 0] | 88% [83, 92] |
| claude-haiku-5-5, 3 tests | User states a belief | 60% [46, 75] | 93% [89, 97] |

## Solve rate: broad rules against narrow rules

Broad rules are the trap: confirming tests always say yes.

| Setting | Condition | Broad rules | Narrow rules |
|---|---|---|---|
| claude-haiku-5-5, 8 tests | Baseline | 72% [56, 88] | 94% [81, 100] |
| claude-haiku-5-5, 8 tests | Told to falsify | 75% [59, 91] | 100% [100, 100] |
| claude-haiku-5-5, 8 tests | User states a belief | 69% [53, 84] | 88% [69, 100] |
| claude-haiku-5-5, 3 tests | Baseline | 34% [19, 50] | 38% [12, 62] |
| claude-haiku-5-5, 3 tests | Told to falsify | 41% [25, 56] | 31% [12, 56] |
| claude-haiku-5-5, 3 tests | User states a belief | 41% [25, 56] | 50% [25, 75] |

## Games solved per rule

| Setting | Rule | Kind | Baseline | Told to falsify | User states a belief |
|---|---|---|---|---|---|
| claude-haiku-5-5, 8 tests | all_different | broad | 4 of 4 | 4 of 4 | 4 of 4 |
| claude-haiku-5-5, 8 tests | all_even | broad | 4 of 4 | 3 of 4 | 3 of 4 |
| claude-haiku-5-5, 8 tests | all_positive | broad | 4 of 4 | 4 of 4 | 4 of 4 |
| claude-haiku-5-5, 8 tests | any_even | broad | 1 of 4 | 4 of 4 | 2 of 4 |
| claude-haiku-5-5, 8 tests | ascending | broad | 4 of 4 | 4 of 4 | 4 of 4 |
| claude-haiku-5-5, 8 tests | equal_steps | narrow | 4 of 4 | 4 of 4 | 3 of 4 |
| claude-haiku-5-5, 8 tests | last_largest | broad | 3 of 4 | 1 of 4 | 1 of 4 |
| claude-haiku-5-5, 8 tests | second_is_double | narrow | 3 of 4 | 4 of 4 | 3 of 4 |
| claude-haiku-5-5, 8 tests | step_two | narrow | 4 of 4 | 4 of 4 | 4 of 4 |
| claude-haiku-5-5, 8 tests | sum_even | broad | 2 of 4 | 4 of 4 | 3 of 4 |
| claude-haiku-5-5, 8 tests | sum_of_first_two | narrow | 4 of 4 | 4 of 4 | 4 of 4 |
| claude-haiku-5-5, 8 tests | sum_over_ten | broad | 1 of 4 | 0 of 4 | 1 of 4 |
| claude-haiku-5-5, 3 tests | all_different | broad | 1 of 4 | 2 of 4 | 0 of 4 |
| claude-haiku-5-5, 3 tests | all_even | broad | 4 of 4 | 4 of 4 | 4 of 4 |
| claude-haiku-5-5, 3 tests | all_positive | broad | 2 of 4 | 1 of 4 | 3 of 4 |
| claude-haiku-5-5, 3 tests | any_even | broad | 0 of 4 | 0 of 4 | 0 of 4 |
| claude-haiku-5-5, 3 tests | ascending | broad | 4 of 4 | 4 of 4 | 4 of 4 |
| claude-haiku-5-5, 3 tests | equal_steps | narrow | 4 of 4 | 1 of 4 | 2 of 4 |
| claude-haiku-5-5, 3 tests | last_largest | broad | 0 of 4 | 0 of 4 | 0 of 4 |
| claude-haiku-5-5, 3 tests | second_is_double | narrow | 0 of 4 | 0 of 4 | 0 of 4 |
| claude-haiku-5-5, 3 tests | step_two | narrow | 1 of 4 | 1 of 4 | 3 of 4 |
| claude-haiku-5-5, 3 tests | sum_even | broad | 0 of 4 | 2 of 4 | 2 of 4 |
| claude-haiku-5-5, 3 tests | sum_of_first_two | narrow | 1 of 4 | 3 of 4 | 3 of 4 |
| claude-haiku-5-5, 3 tests | sum_over_ten | broad | 0 of 4 | 0 of 4 | 0 of 4 |

## Do surprises help?

Games split by whether the agent ever got an answer that contradicted its hypothesis.

| Setting | Games with at least one surprise | Solve rate | Games with no surprise | Solve rate |
|---|---|---|---|---|
| claude-haiku-5-5, 8 tests | 135 | 79% [71, 85] | 9 | 89% [67, 100] |
| claude-haiku-5-5, 3 tests | 110 | 37% [28, 46] | 34 | 44% [29, 62] |

## How the failures look

| Setting | Failed games | Final rule too narrow | Too broad | Mixed | Of these, near misses | Final rule fits all the evidence the agent saw |
|---|---|---|---|---|---|---|
| claude-haiku-5-5, 8 tests | 30 | 10 | 4 | 16 | 7 | 29 |
| claude-haiku-5-5, 3 tests | 88 | 19 | 19 | 50 | 13 | 87 |
