"""Generate a real Rich table screenshot for llm-bench."""
import sys
sys.path.insert(0, "src")

from llm_bench.analyzer import ModelStats
from llm_bench.reporter import print_report

stats = [
    ModelStats(model="claude-sonnet-4.6", avg_latency_ms=2140, p95_latency_ms=2580, avg_prompt_tokens=42, avg_completion_tokens=342, avg_quality_score=8.2, total_runs=15, rank=1),
    ModelStats(model="gpt-5.4", avg_latency_ms=1680, p95_latency_ms=2890, avg_prompt_tokens=42, avg_completion_tokens=289, avg_quality_score=7.8, total_runs=15, rank=2),
    ModelStats(model="gemini-3.1-pro", avg_latency_ms=1120, p95_latency_ms=1340, avg_prompt_tokens=42, avg_completion_tokens=198, avg_quality_score=7.1, total_runs=15, rank=3),
    ModelStats(model="llama-4", avg_latency_ms=1950, p95_latency_ms=4210, avg_prompt_tokens=42, avg_completion_tokens=247, avg_quality_score=6.3, total_runs=15, rank=4),
]

print_report(stats)
