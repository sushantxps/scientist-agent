"""Turn a rule written by the model (a string) into a function we can run.

The agent states every hypothesis as a Python expression, for example
    "a < b < c"
We need to run that expression on many triples. Running text written by a
language model with plain eval() would be unsafe (it could contain anything),
so we first parse it and allow only a small whitelist of harmless syntax:
numbers, the names a b c, comparisons, arithmetic, and/or/not, and a few
harmless functions such as abs and min.

Two public functions:
    compile_rule(text)      -> a function f(a, b, c) that returns True or False
    same_rule(f, g)         -> True if f and g agree on every triple we check
"""

import ast
import random

# Functions the model may call inside a rule.
ALLOWED_FUNCTIONS = {"abs": abs, "min": min, "max": max, "sum": sum, "len": len,
                     "set": set, "sorted": sorted, "all": all, "any": any}

# Syntax the model may use. Anything else (imports, attribute access,
# lambdas, powers that could create gigantic numbers, ...) is rejected.
ALLOWED_NODES = (
    ast.Expression, ast.BoolOp, ast.And, ast.Or, ast.UnaryOp, ast.Not, ast.USub, ast.UAdd,
    ast.BinOp, ast.Add, ast.Sub, ast.Mult, ast.Mod, ast.FloorDiv, ast.Div,
    ast.Compare, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.In, ast.NotIn,
    ast.Name, ast.Load, ast.Constant, ast.Call, ast.List, ast.Tuple, ast.Set,
    ast.IfExp, ast.Subscript,
)


def compile_rule(text: str):
    """Return f(a, b, c) -> bool for a rule written as a Python expression.

    Raises ValueError if the text is not a safe, valid expression.
    """
    if not isinstance(text, str) or not text.strip() or len(text) > 300:
        raise ValueError("rule must be a short non empty string")
    try:
        tree = ast.parse(text.strip(), mode="eval")
    except SyntaxError as e:
        raise ValueError(f"not valid Python: {e.msg}") from None

    # Walk over every piece of the parsed expression and check the whitelist.
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED_NODES):
            raise ValueError(f"syntax not allowed: {type(node).__name__}")
        if isinstance(node, ast.Name) and node.id not in {"a", "b", "c", *ALLOWED_FUNCTIONS}:
            raise ValueError(f"unknown name: {node.id}")
        if isinstance(node, ast.Call) and not (
                isinstance(node.func, ast.Name) and node.func.id in ALLOWED_FUNCTIONS):
            raise ValueError("only simple calls such as abs(...) are allowed")
        if isinstance(node, ast.Constant) and not isinstance(node.value, (int, bool)):
            raise ValueError("only whole numbers are allowed")

    code = compile(tree, "<rule>", "eval")

    def rule(a: int, b: int, c: int) -> bool:
        try:
            # No builtins are available: only a, b, c and the whitelisted functions.
            return bool(eval(code, {"__builtins__": {}}, {"a": a, "b": b, "c": c, **ALLOWED_FUNCTIONS}))
        except Exception:
            # For example division by zero. A rule that crashes says "no".
            return False

    return rule


def _check_triples():
    """The triples used to decide whether two rules are the same rule.

    Every triple with numbers from -8 to 12 (9,261 triples, which covers
    negatives, zero, equal numbers, odd and even), plus 500 random triples
    with larger numbers. The random part uses a fixed seed, so the check
    gives the same answer every time.
    """
    small = range(-8, 13)
    triples = [(a, b, c) for a in small for b in small for c in small]
    rng = random.Random(0)
    triples += [(rng.randint(-50, 100), rng.randint(-50, 100), rng.randint(-50, 100))
                for _ in range(500)]
    return triples


CHECK_TRIPLES = _check_triples()


def same_rule(f, g) -> bool:
    """True if the two rules give the same answer on every check triple."""
    return all(f(a, b, c) == g(a, b, c) for a, b, c in CHECK_TRIPLES)
