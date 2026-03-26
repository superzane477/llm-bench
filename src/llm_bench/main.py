from __future__ import annotations

import argparse
import sys

from .client import AIClient
from .runner import BenchRunner, load_suite
from .analyzer import analyze
from .reporter import print_report, export_json, export_html


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(prog="llm-bench", description="Multi-model benchmark toolkit: run comparisons, generate reports")
    sub = parser.add_subparsers(dest="command")

    run_p = sub.add_parser("run", help="Run a benchmark suite from a YAML config")
    run_p.add_argument("config", help="Path to YAML suite config")
    run_p.add_argument("--models", help="Comma-separated model IDs to override config")
    run_p.add_argument("--runs", type=int, help="Number of runs per model (overrides config)")
    run_p.add_argument("--output", "-o", help="Export results to JSON file")
    run_p.add_argument("--html", help="Export HTML report to file")
    run_p.add_argument("--api-key", help="API key (overrides env)")
    run_p.add_argument("--base-url", help="API base URL (overrides env)")

    models_p = sub.add_parser("models", help="List available models from the API")
    models_p.add_argument("--api-key", help="API key (overrides env)")
    models_p.add_argument("--base-url", help="API base URL (overrides env)")

    args = parser.parse_args(argv)

    if args.command == "run":
        suite = load_suite(args.config)
        model_override = args.models.split(",") if args.models else None

        with AIClient(api_key=args.api_key, base_url=args.base_url) as client:
            runner = BenchRunner(client)
            results = runner.run(suite, model_override=model_override, runs_override=args.runs)

        stats = analyze(results)
        print_report(stats)

        if args.output:
            export_json(stats, args.output)
            print(f"\nResults exported to {args.output}")

        if args.html:
            export_html(stats, results, suite.suite, args.html)
            print(f"HTML report saved to {args.html}")

    elif args.command == "models":
        with AIClient(api_key=args.api_key, base_url=args.base_url) as client:
            models = client.fetch_models()
        for m in models:
            print(f"  {m.id:30s}  {m.name:30s}  ({m.provider})")
        if not models:
            print("No models found.")

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
