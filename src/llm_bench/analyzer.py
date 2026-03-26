from __future__ import annotations

import re
from dataclasses import dataclass, field
from collections import defaultdict

from .runner import BenchResult


@dataclass
class ModelStats:
    model: str
    avg_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0
    avg_prompt_tokens: float = 0.0
    avg_completion_tokens: float = 0.0
    avg_quality_score: float = 0.0
    total_runs: int = 0
    rank: int = 0


def _quality_score(output: str) -> float:
    score = 0.0
    length = len(output)

    if 50 <= length <= 3000:
        score += 4.0
    elif length < 50:
        score += 1.0
    else:
        score += 3.0

    bullet_count = len(re.findall(r"^[\-\*\d+\.]", output, re.MULTILINE))
    if bullet_count > 0:
        score += min(3.0, bullet_count * 0.5)
    else:
        score += 1.0

    has_code = "```" in output or "def " in output or "function " in output
    if has_code:
        score += 2.0
    else:
        score += 1.0

    return round(score, 2)


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    sorted_v = sorted(values)
    idx = (pct / 100.0) * (len(sorted_v) - 1)
    lower = int(idx)
    upper = min(lower + 1, len(sorted_v) - 1)
    frac = idx - lower
    return sorted_v[lower] + frac * (sorted_v[upper] - sorted_v[lower])


def analyze(results: list[BenchResult]) -> list[ModelStats]:
    grouped: dict[str, list[BenchResult]] = defaultdict(list)
    for r in results:
        grouped[r.model].append(r)

    stats: list[ModelStats] = []
    for model, runs in grouped.items():
        latencies = [r.latency_ms for r in runs]
        quality_scores = [_quality_score(r.output) for r in runs]

        stats.append(ModelStats(
            model=model,
            avg_latency_ms=round(sum(latencies) / len(latencies), 2),
            p95_latency_ms=round(_percentile(latencies, 95), 2),
            avg_prompt_tokens=round(sum(r.prompt_tokens for r in runs) / len(runs), 1),
            avg_completion_tokens=round(sum(r.completion_tokens for r in runs) / len(runs), 1),
            avg_quality_score=round(sum(quality_scores) / len(quality_scores), 2),
            total_runs=len(runs),
        ))

    stats.sort(key=lambda s: (-s.avg_quality_score, s.avg_latency_ms))
    for i, s in enumerate(stats):
        s.rank = i + 1

    return stats
