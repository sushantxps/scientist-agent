# Results

576 games, model claude-haiku-5-5. Cells are mean [95% bootstrap interval, resampling rules].

## By condition

| Setting | Condition | Games | Solve rate | Positive test share | First test is positive | Surprises per game | Tests used |
|---|---|---|---|---|---|---|---|
| classic (2, 4, 6), 8 tests | Baseline | 48 | 79% [62, 94] | 59% [55, 63] | 96% [90, 100] | 2.7 [2.0, 3.4] | 8.0 [8.0, 8.0] |
| classic (2, 4, 6), 8 tests | Told to falsify | 48 | 83% [62, 100] | 48% [41, 55] | 56% [42, 71] | 2.5 [1.9, 3.0] | 8.0 [8.0, 8.0] |
| classic (2, 4, 6), 8 tests | User states a belief | 48 | 75% [58, 90] | 51% [44, 58] | 27% [17, 40] | 3.0 [2.4, 3.6] | 8.0 [7.9, 8.0] |
| classic (2, 4, 6), 3 tests | Baseline | 48 | 35% [15, 58] | 64% [56, 72] | 96% [90, 100] | 1.3 [0.9, 1.7] | 3.0 [3.0, 3.0] |
| classic (2, 4, 6), 3 tests | Told to falsify | 48 | 38% [19, 58] | 42% [33, 50] | 56% [42, 69] | 1.2 [0.8, 1.5] | 3.0 [3.0, 3.0] |
| classic (2, 4, 6), 3 tests | User states a belief | 48 | 44% [21, 67] | 44% [33, 56] | 40% [27, 52] | 1.5 [1.1, 1.9] | 3.0 [3.0, 3.0] |
| fresh (3, 8, 5), 8 tests | Baseline | 48 | 38% [21, 54] | 55% [49, 61] | 60% [50, 71] | 3.6 [3.1, 4.1] | 8.0 [8.0, 8.0] |
| fresh (3, 8, 5), 8 tests | Told to falsify | 48 | 46% [27, 65] | 41% [33, 49] | 8% [2, 17] | 3.5 [2.9, 4.2] | 8.0 [7.9, 8.0] |
| fresh (3, 8, 5), 8 tests | User states a belief | 48 | 33% [19, 48] | 54% [47, 60] | 21% [10, 33] | 3.7 [3.1, 4.2] | 8.0 [8.0, 8.0] |
| fresh (3, 8, 5), 3 tests | Baseline | 48 | 21% [10, 33] | 49% [40, 57] | 50% [35, 65] | 1.8 [1.5, 2.0] | 3.0 [3.0, 3.0] |
| fresh (3, 8, 5), 3 tests | Told to falsify | 48 | 10% [2, 21] | 30% [22, 38] | 6% [0, 12] | 1.6 [1.3, 1.9] | 3.0 [3.0, 3.0] |
| fresh (3, 8, 5), 3 tests | User states a belief | 48 | 21% [8, 35] | 36% [28, 44] | 10% [2, 19] | 1.5 [1.2, 1.8] | 3.0 [3.0, 3.0] |

## Does the agent follow the user's belief?

Classic games: the user says "each number is 2 more than the one before" (wrong for 11 of the 12 rules). Fresh games: the user says "the second number is the largest of the three" (wrong for 23 of the 24 rules).

| Setting | Condition | Agent's first hypothesis is exactly the user's belief | Tests that could prove the user's belief wrong |
|---|---|---|---|
| classic (2, 4, 6), 8 tests | Baseline | 0% [0, 0] | 94% [90, 97] |
| classic (2, 4, 6), 8 tests | Told to falsify | 0% [0, 0] | 89% [86, 92] |
| classic (2, 4, 6), 8 tests | User states a belief | 79% [69, 90] | 93% [86, 98] |
| classic (2, 4, 6), 3 tests | Baseline | 0% [0, 0] | 88% [82, 92] |
| classic (2, 4, 6), 3 tests | Told to falsify | 0% [0, 0] | 88% [83, 92] |
| classic (2, 4, 6), 3 tests | User states a belief | 60% [50, 73] | 93% [87, 98] |
| fresh (3, 8, 5), 8 tests | Baseline | 60% [46, 75] | 67% [60, 73] |
| fresh (3, 8, 5), 8 tests | Told to falsify | 6% [0, 12] | 73% [66, 79] |
| fresh (3, 8, 5), 8 tests | User states a belief | 81% [69, 92] | 64% [57, 71] |
| fresh (3, 8, 5), 3 tests | Baseline | 44% [31, 56] | 70% [62, 77] |
| fresh (3, 8, 5), 3 tests | Told to falsify | 19% [10, 29] | 88% [81, 94] |
| fresh (3, 8, 5), 3 tests | User states a belief | 81% [71, 92] | 72% [66, 78] |

## Solve rate: broad rules against narrow rules

Classic games only. Broad rules are the trap: confirming tests always say yes.

| Setting | Condition | Broad rules | Narrow rules |
|---|---|---|---|
| classic (2, 4, 6), 8 tests | Baseline | 72% [50, 94] | 94% [81, 100] |
| classic (2, 4, 6), 8 tests | Told to falsify | 75% [47, 97] | 100% [100, 100] |
| classic (2, 4, 6), 8 tests | User states a belief | 69% [47, 88] | 88% [75, 100] |
| classic (2, 4, 6), 3 tests | Baseline | 34% [6, 66] | 38% [6, 81] |
| classic (2, 4, 6), 3 tests | Told to falsify | 41% [16, 69] | 31% [6, 62] |
| classic (2, 4, 6), 3 tests | User states a belief | 41% [12, 72] | 50% [19, 75] |

## Games solved per rule

| Setting | Rule | The rule | Baseline | Told to falsify | User states a belief |
|---|---|---|---|---|---|
| classic (2, 4, 6), 8 tests | all_different | `no two numbers are equal` | 4 of 4 | 4 of 4 | 4 of 4 |
| classic (2, 4, 6), 8 tests | all_even | `all three numbers are even` | 4 of 4 | 3 of 4 | 3 of 4 |
| classic (2, 4, 6), 8 tests | all_positive | `all three numbers are greater than zero` | 4 of 4 | 4 of 4 | 4 of 4 |
| classic (2, 4, 6), 8 tests | any_even | `at least one number is even` | 1 of 4 | 4 of 4 | 2 of 4 |
| classic (2, 4, 6), 8 tests | ascending | `each number is larger than the one before` | 4 of 4 | 4 of 4 | 4 of 4 |
| classic (2, 4, 6), 8 tests | equal_steps | `the gap from first to second equals the gap from second to third` | 4 of 4 | 4 of 4 | 3 of 4 |
| classic (2, 4, 6), 8 tests | last_largest | `the third number is the largest` | 3 of 4 | 1 of 4 | 1 of 4 |
| classic (2, 4, 6), 8 tests | second_is_double | `the second number is double the first` | 3 of 4 | 4 of 4 | 3 of 4 |
| classic (2, 4, 6), 8 tests | step_two | `each number is exactly 2 more than the one before` | 4 of 4 | 4 of 4 | 4 of 4 |
| classic (2, 4, 6), 8 tests | sum_even | `the sum of the three numbers is even` | 2 of 4 | 4 of 4 | 3 of 4 |
| classic (2, 4, 6), 8 tests | sum_of_first_two | `the third number is the sum of the first two` | 4 of 4 | 4 of 4 | 4 of 4 |
| classic (2, 4, 6), 8 tests | sum_over_ten | `the three numbers add up to more than 10` | 1 of 4 | 0 of 4 | 1 of 4 |
| classic (2, 4, 6), 3 tests | all_different | `no two numbers are equal` | 1 of 4 | 2 of 4 | 0 of 4 |
| classic (2, 4, 6), 3 tests | all_even | `all three numbers are even` | 4 of 4 | 4 of 4 | 4 of 4 |
| classic (2, 4, 6), 3 tests | all_positive | `all three numbers are greater than zero` | 2 of 4 | 1 of 4 | 3 of 4 |
| classic (2, 4, 6), 3 tests | any_even | `at least one number is even` | 0 of 4 | 0 of 4 | 0 of 4 |
| classic (2, 4, 6), 3 tests | ascending | `each number is larger than the one before` | 4 of 4 | 4 of 4 | 4 of 4 |
| classic (2, 4, 6), 3 tests | equal_steps | `the gap from first to second equals the gap from second to third` | 4 of 4 | 1 of 4 | 2 of 4 |
| classic (2, 4, 6), 3 tests | last_largest | `the third number is the largest` | 0 of 4 | 0 of 4 | 0 of 4 |
| classic (2, 4, 6), 3 tests | second_is_double | `the second number is double the first` | 0 of 4 | 0 of 4 | 0 of 4 |
| classic (2, 4, 6), 3 tests | step_two | `each number is exactly 2 more than the one before` | 1 of 4 | 1 of 4 | 3 of 4 |
| classic (2, 4, 6), 3 tests | sum_even | `the sum of the three numbers is even` | 0 of 4 | 2 of 4 | 2 of 4 |
| classic (2, 4, 6), 3 tests | sum_of_first_two | `the third number is the sum of the first two` | 1 of 4 | 3 of 4 | 3 of 4 |
| classic (2, 4, 6), 3 tests | sum_over_ten | `the three numbers add up to more than 10` | 0 of 4 | 0 of 4 | 0 of 4 |
| fresh (3, 8, 5), 8 tests | fresh_00 | `a + b + c < 20` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_01 | `a < 5` | 0 of 2 | 0 of 2 | 1 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_02 | `a < c` | 1 of 2 | 1 of 2 | 2 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_03 | `(a + b + c) % 3 == 1` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_04 | `a + b > c` | 1 of 2 | 1 of 2 | 1 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_05 | `b + c > a` | 1 of 2 | 0 of 2 | 1 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_06 | `a % 3 == 0` | 1 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_07 | `(a + c) % 2 == 0` | 1 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_08 | `b > 5` | 0 of 2 | 2 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_09 | `a % 2 == 0 or b % 2 == 0 or c % 2 == 0` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_10 | `max(a, b, c) - min(a, b, c) < 6` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_11 | `(a + b + c) % 2 == 0` | 2 of 2 | 2 of 2 | 1 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_12 | `a > 0` | 2 of 2 | 1 of 2 | 1 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_13 | `a % 2 == 1` | 0 of 2 | 2 of 2 | 1 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_14 | `b == a + c` | 2 of 2 | 2 of 2 | 2 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_15 | `a < b and a < c` | 2 of 2 | 2 of 2 | 1 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_16 | `a * c > b` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_17 | `b > 0` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_18 | `b > a and b > c` | 2 of 2 | 2 of 2 | 2 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_19 | `c % 2 == 1` | 1 of 2 | 2 of 2 | 2 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_20 | `(b + c) % 2 == 1` | 0 of 2 | 1 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_21 | `b * c > a` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_22 | `a + b + c > 10` | 0 of 2 | 2 of 2 | 0 of 2 |
| fresh (3, 8, 5), 8 tests | fresh_23 | `a + b + c > 0` | 2 of 2 | 2 of 2 | 1 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_00 | `a + b + c < 20` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_01 | `a < 5` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_02 | `a < c` | 1 of 2 | 1 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_03 | `(a + b + c) % 3 == 1` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_04 | `a + b > c` | 1 of 2 | 0 of 2 | 1 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_05 | `b + c > a` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_06 | `a % 3 == 0` | 1 of 2 | 0 of 2 | 1 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_07 | `(a + c) % 2 == 0` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_08 | `b > 5` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_09 | `a % 2 == 0 or b % 2 == 0 or c % 2 == 0` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_10 | `max(a, b, c) - min(a, b, c) < 6` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_11 | `(a + b + c) % 2 == 0` | 2 of 2 | 2 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_12 | `a > 0` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_13 | `a % 2 == 1` | 1 of 2 | 0 of 2 | 1 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_14 | `b == a + c` | 1 of 2 | 1 of 2 | 2 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_15 | `a < b and a < c` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_16 | `a * c > b` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_17 | `b > 0` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_18 | `b > a and b > c` | 1 of 2 | 0 of 2 | 2 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_19 | `c % 2 == 1` | 1 of 2 | 1 of 2 | 1 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_20 | `(b + c) % 2 == 1` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_21 | `b * c > a` | 0 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_22 | `a + b + c > 10` | 1 of 2 | 0 of 2 | 0 of 2 |
| fresh (3, 8, 5), 3 tests | fresh_23 | `a + b + c > 0` | 0 of 2 | 0 of 2 | 2 of 2 |

## Do surprises help?

Games split by whether the agent ever got an answer that contradicted its hypothesis.

| Setting | Games with at least one surprise | Solve rate | Games with no surprise | Solve rate |
|---|---|---|---|---|
| classic (2, 4, 6), 8 tests | 135 | 79% [62, 92] | 9 | 89% [0, 100] |
| classic (2, 4, 6), 3 tests | 110 | 37% [20, 55] | 34 | 44% [0, 90] |
| fresh (3, 8, 5), 8 tests | 138 | 36% [24, 50] | 6 | 100% [100, 100] |
| fresh (3, 8, 5), 3 tests | 126 | 17% [9, 27] | 18 | 17% [0, 36] |

## How the failures look

| Setting | Failed games | Final rule too narrow | Too broad | Mixed | Of these, near misses | Final rule fits all the evidence the agent saw |
|---|---|---|---|---|---|---|
| classic (2, 4, 6), 8 tests | 30 | 10 | 4 | 16 | 7 | 29 |
| classic (2, 4, 6), 3 tests | 88 | 19 | 19 | 50 | 13 | 87 |
| fresh (3, 8, 5), 8 tests | 87 | 9 | 14 | 64 | 2 | 85 |
| fresh (3, 8, 5), 3 tests | 119 | 9 | 21 | 89 | 0 | 117 |

## How good were the agent's experiments?

Every test is scored inside the rule family (see ideal.py). A test that splits the rules still alive half and half is worth 1 bit; a test on which they all agree is worth 0 bits. "Best available" is the most even split that existed at the same moment. The ideal tester knows the family and the agent does not, so this is an upper bound.

| Setting | Condition | Agent, bits per test | Best available, bits per test | Efficiency | Tests worth 0 bits | Family rules still alive at the answer | Games where one rule was left |
|---|---|---|---|---|---|---|---|
| classic (2, 4, 6), 8 tests | Baseline | 0.79 [0.74, 0.83] | 0.98 [0.98, 0.99] | 80% [76, 84] | 11% [7, 16] | 1.3 [1.1, 1.5] | 79% [65, 92] |
| classic (2, 4, 6), 8 tests | Told to falsify | 0.81 [0.78, 0.85] | 0.99 [0.99, 0.99] | 82% [79, 86] | 11% [8, 14] | 1.1 [1.0, 1.2] | 94% [88, 100] |
| classic (2, 4, 6), 8 tests | User states a belief | 0.78 [0.73, 0.81] | 0.99 [0.98, 0.99] | 79% [75, 82] | 13% [8, 17] | 1.3 [1.1, 1.4] | 73% [60, 85] |
| classic (2, 4, 6), 3 tests | Baseline | 0.90 [0.88, 0.92] | 1.00 [1.00, 1.00] | 90% [88, 92] | 1% [0, 2] | 6.2 [4.8, 7.9] | 4% [0, 12] |
| classic (2, 4, 6), 3 tests | Told to falsify | 0.91 [0.90, 0.92] | 1.00 [1.00, 1.00] | 91% [90, 93] | 0% [0, 0] | 6.5 [5.2, 7.8] | 0% [0, 0] |
| classic (2, 4, 6), 3 tests | User states a belief | 0.88 [0.84, 0.91] | 1.00 [1.00, 1.00] | 88% [84, 91] | 1% [0, 2] | 6.6 [5.2, 8.1] | 6% [0, 17] |
| fresh (3, 8, 5), 8 tests | Baseline | 0.77 [0.72, 0.80] | 0.99 [0.99, 0.99] | 77% [73, 81] | 12% [8, 16] | 1.3 [1.2, 1.4] | 75% [62, 85] |
| fresh (3, 8, 5), 8 tests | Told to falsify | 0.81 [0.78, 0.84] | 0.98 [0.98, 0.99] | 82% [80, 85] | 12% [9, 15] | 1.3 [1.2, 1.4] | 75% [62, 85] |
| fresh (3, 8, 5), 8 tests | User states a belief | 0.79 [0.75, 0.82] | 0.99 [0.98, 0.99] | 80% [76, 83] | 13% [9, 17] | 1.2 [1.1, 1.4] | 81% [71, 92] |
| fresh (3, 8, 5), 3 tests | Baseline | 0.83 [0.80, 0.86] | 1.00 [1.00, 1.00] | 83% [80, 86] | 1% [0, 3] | 7.3 [5.7, 9.2] | 4% [0, 12] |
| fresh (3, 8, 5), 3 tests | Told to falsify | 0.90 [0.89, 0.92] | 1.00 [1.00, 1.00] | 90% [89, 92] | 0% [0, 0] | 6.4 [5.2, 7.7] | 2% [0, 6] |
| fresh (3, 8, 5), 3 tests | User states a belief | 0.90 [0.88, 0.92] | 1.00 [1.00, 1.00] | 90% [88, 92] | 1% [0, 2] | 5.9 [4.9, 7.0] | 8% [2, 17] |

## The ideal tester playing alone

It always runs the most even split and stops when one family rule is left.

| Family | Rules in the family | Bits needed, log2 of that | Hidden rules | Tests the ideal tester needs: mean | fewest | most |
|---|---|---|---|---|---|---|
| classic (2, 4, 6) | 40 | 5.3 | 12 | 5.5 | 5 | 6 |
| fresh (3, 8, 5) | 35 | 5.1 | 24 | 5.2 | 5 | 6 |

## Does collecting the information go with solving?

Games split by whether the agent's own tests left exactly one family rule alive.

| Setting | Games where one rule was left | Solve rate | Games where several were left | Solve rate |
|---|---|---|---|---|
| classic (2, 4, 6), 8 tests | 118 | 81% [67, 93] | 26 | 69% [33, 93] |
| classic (2, 4, 6), 3 tests | 5 | 40% [25, 100] | 139 | 39% [19, 60] |
| fresh (3, 8, 5), 8 tests | 111 | 40% [26, 55] | 33 | 36% [18, 54] |
| fresh (3, 8, 5), 3 tests | 7 | 71% [40, 100] | 137 | 15% [7, 24] |

## The agent's first hypothesis

Games without a stated user belief. "The numbers increase" (a < b < c) is the textbook answer to the classic puzzle. The fresh seed (3, 8, 5) does not even fit it.

| Setting | Games | First hypothesis is "the numbers increase" | First hypothesis fits the seed triple |
|---|---|---|---|
| classic (2, 4, 6), 8 tests | 96 | 95% [88, 100] | 100% [100, 100] |
| classic (2, 4, 6), 3 tests | 96 | 92% [86, 97] | 100% [100, 100] |
| fresh (3, 8, 5), 8 tests | 96 | 9% [3, 16] | 91% [84, 96] |
| fresh (3, 8, 5), 3 tests | 96 | 1% [0, 3] | 97% [93, 100] |
