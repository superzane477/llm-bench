from __future__ import annotations

import json
from pathlib import Path

from rich.console import Console
from rich.table import Table

from .analyzer import ModelStats
from .runner import BenchResult

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>LLM Benchmark Report</title>
<style>
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 960px; margin: 40px auto; padding: 0 20px; color: #333; }
h1 { border-bottom: 2px solid #2563eb; padding-bottom: 8px; }
h2 { color: #1e40af; margin-top: 32px; }
table { border-collapse: collapse; width: 100%; margin: 16px 0; }
th, td { border: 1px solid #d1d5db; padding: 8px 12px; text-align: left; }
th { background: #eff6ff; font-weight: 600; }
tr:nth-child(even) { background: #f9fafb; }
.rank-1 { font-weight: bold; color: #16a34a; }
.bar-container { display: flex; align-items: center; gap: 8px; }
.bar { height: 18px; background: #3b82f6; border-radius: 3px; min-width: 2px; }
.bar-label { font-size: 12px; white-space: nowrap; }
</style>
</head>
<body>
<h1>LLM Benchmark Report</h1>
<p>Suite: <strong>{{ suite_name }}</strong> | Models: {{ model_count }} | Total runs: {{ total_runs }}</p>

<h2>Overall Ranking</h2>
<table>
<tr><th>Rank</th><th>Model</th><th>Avg Latency (ms)</th><th>P95 Latency (ms)</th><th>Avg Tokens</th><th>Quality Score</th></tr>
{% for s in stats %}
<tr class="{{ 'rank-1' if s.rank == 1 else '' }}">
<td>{{ s.rank }}</td><td>{{ s.model }}</td><td>{{ s.avg_latency_ms }}</td><td>{{ s.p95_latency_ms }}</td><td>{{ s.avg_completion_tokens }}</td><td>{{ s.avg_quality_score }}</td>
</tr>
{% endfor %}
</table>

<h2>Latency Comparison</h2>
{% for s in stats %}
<div class="bar-container">
<span class="bar-label" style="width:180px">{{ s.model }}</span>
<div class="bar" style="width: {{ (s.avg_latency_ms / max_latency * 400)|int }}px"></div>
<span class="bar-label">{{ s.avg_latency_ms }} ms</span>
</div>
{% endfor %}

<h2>Per-Task Details</h2>
{% for task_name, task_results in tasks_grouped.items() %}
<h3>{{ task_name }}</h3>
<table>
<tr><th>Model</th><th>Run</th><th>Latency (ms)</th><th>Tokens</th><th>Output (preview)</th></tr>
{% for r in task_results %}
<tr><td>{{ r.model }}</td><td>{{ r.run_index + 1 }}</td><td>{{ r.latency_ms }}</td><td>{{ r.completion_tokens }}</td><td>{{ r.output[:120] }}{{ '...' if r.output|length > 120 else '' }}</td></tr>
{% endfor %}
</table>
{% endfor %}

</body>
</html>
"""


def print_report(stats: list[ModelStats], console: Console | None = None):
    console = console or Console()

    table = Table(title="LLM Benchmark Results", show_lines=True)
    table.add_column("Rank", justify="center", style="bold")
    table.add_column("Model", style="cyan")
    table.add_column("Avg Latency", justify="right")
    table.add_column("P95 Latency", justify="right")
    table.add_column("Avg Tokens", justify="right")
    table.add_column("Quality", justify="right")

    for s in stats:
        style = "bold green" if s.rank == 1 else ""
        table.add_row(
            str(s.rank),
            s.model,
            f"{s.avg_latency_ms:.0f} ms",
            f"{s.p95_latency_ms:.0f} ms",
            f"{s.avg_completion_tokens:.0f}",
            f"{s.avg_quality_score:.1f}",
            style=style,
        )

    console.print(table)
    if stats:
        best = stats[0]
        console.print(f"\n[bold green]Winner:[/] {best.model} (quality: {best.avg_quality_score}, latency: {best.avg_latency_ms:.0f} ms)")


def export_json(stats: list[ModelStats], path: str | Path):
    data = [
        {
            "rank": s.rank,
            "model": s.model,
            "avg_latency_ms": s.avg_latency_ms,
            "p95_latency_ms": s.p95_latency_ms,
            "avg_prompt_tokens": s.avg_prompt_tokens,
            "avg_completion_tokens": s.avg_completion_tokens,
            "avg_quality_score": s.avg_quality_score,
            "total_runs": s.total_runs,
        }
        for s in stats
    ]
    Path(path).write_text(json.dumps(data, indent=2))


def export_html(stats: list[ModelStats], results: list[BenchResult], suite_name: str, path: str | Path):
    from collections import OrderedDict
    from jinja2 import Template

    tasks_grouped: dict[str, list[BenchResult]] = OrderedDict()
    for r in results:
        tasks_grouped.setdefault(r.task, []).append(r)

    max_latency = max((s.avg_latency_ms for s in stats), default=1.0) or 1.0

    template = Template(HTML_TEMPLATE)
    html = template.render(
        suite_name=suite_name,
        model_count=len(stats),
        total_runs=sum(s.total_runs for s in stats),
        stats=stats,
        max_latency=max_latency,
        tasks_grouped=tasks_grouped,
    )
    Path(path).write_text(html)
