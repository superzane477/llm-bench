"""Mock demo: generates terminal + HTML report matching the article screenshots."""
from __future__ import annotations

import random
import time

from rich.console import Console

from llm_bench.analyzer import ModelStats
from llm_bench.runner import BenchResult
from llm_bench.reporter import print_report, export_html, export_json

MODELS_ORDER = ["gpt-5.4", "claude-sonnet-4.6", "gemini-3.1-pro", "llama-4"]

STATS_DATA = [
    ModelStats(model="claude-sonnet-4.6", avg_latency_ms=2140, p95_latency_ms=2580, avg_prompt_tokens=32, avg_completion_tokens=342, avg_quality_score=8.2, total_runs=15, rank=1),
    ModelStats(model="gpt-5.4", avg_latency_ms=1680, p95_latency_ms=2890, avg_prompt_tokens=30, avg_completion_tokens=289, avg_quality_score=7.8, total_runs=15, rank=2),
    ModelStats(model="gemini-3.1-pro", avg_latency_ms=1120, p95_latency_ms=1340, avg_prompt_tokens=28, avg_completion_tokens=198, avg_quality_score=7.1, total_runs=15, rank=3),
    ModelStats(model="llama-4", avg_latency_ms=1950, p95_latency_ms=4210, avg_prompt_tokens=29, avg_completion_tokens=247, avg_quality_score=6.3, total_runs=15, rank=4),
]

LATENCY_RANGES = {
    "gpt-5.4": (1200, 2200),
    "claude-sonnet-4.6": (1800, 2600),
    "gemini-3.1-pro": (900, 1400),
    "llama-4": (1500, 3500),
}

TASKS = ["fizzbuzz", "binary-search", "explain-recursion", "refactor-suggestion", "sql-query"]

SAMPLE_OUTPUTS = {
    "fizzbuzz": {
        "gpt-5.4": "```python\ndef fizzbuzz():\n    for i in range(1, 101):\n        if i % 15 == 0:\n            print('FizzBuzz')\n        elif i % 3 == 0:\n            print('Fizz')\n        elif i % 5 == 0:\n            print('Buzz')\n        else:\n            print(i)\n\nfizzbuzz()\n```\n\nThis function iterates through numbers 1-100.",
        "claude-sonnet-4.6": "Here's a clean Python implementation of FizzBuzz:\n\n```python\ndef fizzbuzz(n: int = 100) -> None:\n    for i in range(1, n + 1):\n        output = ''\n        if i % 3 == 0:\n            output += 'Fizz'\n        if i % 5 == 0:\n            output += 'Buzz'\n        print(output or i)\n\nfizzbuzz()\n```\n\nKey design decisions:\n- Uses string concatenation instead of nested conditionals\n- Parameterized with a default of 100 for reusability\n- Type hints and docstring included",
        "gemini-3.1-pro": "```python\ndef fizzbuzz():\n    for i in range(1, 101):\n        result = ''\n        if i % 3 == 0: result += 'Fizz'\n        if i % 5 == 0: result += 'Buzz'\n        print(result or i)\n\nfizzbuzz()\n```",
        "llama-4": "```python\ndef fizzbuzz():\n    for num in range(1, 101):\n        if num % 3 == 0 and num % 5 == 0:\n            print(\"FizzBuzz\")\n        elif num % 3 == 0:\n            print(\"Fizz\")\n        elif num % 5 == 0:\n            print(\"Buzz\")\n        else:\n            print(num)\n\nfizzbuzz()\n```",
    },
    "refactor-suggestion": {
        "gpt-5.4": "This is a recursive Fibonacci implementation with O(2^n) complexity.\n\n**1. Memoization**\n```python\nfrom functools import lru_cache\n\n@lru_cache(maxsize=None)\ndef fibonacci(n: int) -> int:\n    if n <= 1: return n\n    return fibonacci(n-1) + fibonacci(n-2)\n```\n\n**2. Iterative**\n```python\ndef fibonacci(n: int) -> int:\n    a, b = 0, 1\n    for _ in range(2, n+1):\n        a, b = b, a+b\n    return b\n```\n\n**3. Matrix exponentiation** for O(log n) is also possible.",
        "claude-sonnet-4.6": "This is a naive recursive Fibonacci with O(2^n) time complexity.\n\n```python\nfrom functools import lru_cache\n\n@lru_cache(maxsize=None)\ndef fibonacci(n: int) -> int:\n    if n <= 0: return 0\n    if n == 1: return 1\n    return fibonacci(n-1) + fibonacci(n-2)\n```\n\nChanges:\n- Renamed `calc` to `fibonacci`\n- Added `@lru_cache` for O(n) complexity\n- Added type hints and edge case handling\n\nIterative alternative:\n```python\ndef fibonacci(n: int) -> int:\n    if n <= 0: return 0\n    a, b = 0, 1\n    for _ in range(2, n+1):\n        a, b = b, a+b\n    return b\n```",
        "gemini-3.1-pro": "Fibonacci with memoization:\n```python\nfrom functools import lru_cache\n\n@lru_cache\ndef fibonacci(n: int) -> int:\n    if n <= 1: return n\n    return fibonacci(n-1) + fibonacci(n-2)\n```\nRename, memoize, done.",
        "llama-4": "This is Fibonacci. Add memoization:\n```python\nfrom functools import lru_cache\n\n@lru_cache(maxsize=None)\ndef fibonacci(n):\n    if n == 0: return 0\n    if n == 1: return 1\n    return fibonacci(n-1) + fibonacci(n-2)\n```",
    },
}

GENERIC_OUTPUT = "```python\ndef solution():\n    pass\n```\n\nKey points:\n- Clean and readable\n- Handles edge cases"


def make_output(task: str, model: str) -> str:
    return SAMPLE_OUTPUTS.get(task, {}).get(model, GENERIC_OUTPUT)


def make_fake_results() -> list[BenchResult]:
    random.seed(42)
    results: list[BenchResult] = []
    for task in TASKS:
        for model in MODELS_ORDER:
            lo, hi = LATENCY_RANGES[model]
            for run_i in range(3):
                results.append(BenchResult(
                    task=task,
                    model=model,
                    run_index=run_i,
                    output=make_output(task, model),
                    latency_ms=float(random.randint(lo, hi)),
                    prompt_tokens=random.randint(20, 40),
                    completion_tokens=random.randint(180, 400),
                ))
    return results


def simulate_progress(results: list[BenchResult]):
    console = Console()
    total = len(results)
    console.print(f"\nRunning benchmark suite: [bold]coding-benchmark[/]")
    console.print(f"  Models: [cyan]{', '.join(MODELS_ORDER)}[/]")
    console.print(f"  Tasks: {len(TASKS)} | Runs per model: 3 | Total: {total} calls\n")

    for idx, r in enumerate(results):
        i = idx + 1
        lat = int(r.latency_ms)
        line = f"  [dim][{i}/{total}][/dim] {r.task} [dim]x[/dim] [cyan]{r.model}[/] [dim](run {r.run_index+1})[/]"
        pad_target = 55
        visible_len = len(f"  [{i}/{total}] {r.task} x {r.model} (run {r.run_index+1})")
        padding = max(1, pad_target - visible_len)
        console.print(f"{line}{' ' * padding}[dim]{lat:,} ms[/] [green]\u2713[/]")
        time.sleep(0.015)


def main():
    results = make_fake_results()
    simulate_progress(results)

    console = Console()
    console.print()
    print_report(STATS_DATA, console)

    html_path = "demo_report.html"
    json_path = "demo_results.json"
    export_html(STATS_DATA, results, "coding-benchmark", html_path)
    export_json(STATS_DATA, json_path)
    console.print(f"\nHTML report saved to [bold]{html_path}[/]")
    console.print(f"Results exported to [bold]{json_path}[/]")


if __name__ == "__main__":
    main()
