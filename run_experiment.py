"""Run the whole experiment: every rule x every condition x several repeats.

Example (uses the Claude Code login, no API key needed):
    python run_experiment.py --backend cli --model haiku --repeats 4

Example (uses the Anthropic API):
    python run_experiment.py --backend api --model claude-haiku-5-5 --repeats 4

The fresh rule family (rules the model cannot have memorised):
    python run_experiment.py --backend cli --model haiku --family fresh --repeats 2

Each game is saved as one JSON file in results/games/. If you stop the script
and start it again, finished games are skipped, so nothing is paid for twice.
"""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from agent import CONDITIONS, play_game
from llm import make_backend
from rules import HIDDEN_RULES

OUT_DIR = Path("results/games")


def run_one(backend_kind, model, rule, condition, repeat, max_tests):
    """Play one game and save it. Returns a one line summary."""
    path = OUT_DIR / f"{model}__t{max_tests}__{rule.name}__{condition}__r{repeat}.json"
    if path.exists():
        return f"skip   {path.name}"
    llm = make_backend(backend_kind, model)      # a fresh backend per game keeps games independent
    game = play_game(llm, rule, condition, max_tests)
    game["repeat"] = repeat
    path.write_text(json.dumps(game, indent=1))
    return f"{'SOLVED' if game['solved'] else 'failed'} {path.name}  tests={len(game['tests'])}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--backend", choices=["cli", "api"], required=True)
    p.add_argument("--model", required=True, help='for example "haiku" (cli) or "claude-haiku-5-5" (api)')
    p.add_argument("--repeats", type=int, default=4, help="games per (rule, condition)")
    p.add_argument("--max-tests", type=int, default=8, help="experiments the agent may run per game")
    p.add_argument("--workers", type=int, default=8, help="games played at the same time")
    p.add_argument("--conditions", nargs="+", default=CONDITIONS, choices=CONDITIONS)
    p.add_argument("--family", choices=list(HIDDEN_RULES), default="classic",
                   help="classic = the 12 rules that start from (2, 4, 6); "
                        "fresh = 24 generated rules that start from (3, 8, 5)")
    args = p.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [(args.backend, args.model, rule, cond, rep, args.max_tests)
            for rule in HIDDEN_RULES[args.family] for cond in args.conditions for rep in range(args.repeats)]
    print(f"{len(jobs)} games to play")

    # Games do not depend on each other, so we play several at once.
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_one, *job) for job in jobs]
        for i, fut in enumerate(as_completed(futures), 1):
            try:
                print(f"[{i}/{len(jobs)}] {fut.result()}", flush=True)
            except Exception as e:                 # one broken game must not stop the rest
                print(f"[{i}/{len(jobs)}] ERROR {type(e).__name__}: {e}", flush=True)


if __name__ == "__main__":
    main()
