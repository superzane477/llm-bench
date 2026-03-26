# LLM Bench

A multi-model benchmark toolkit. Define tasks in YAML, run them across multiple AI models, and generate comparison reports with latency, token usage, and quality metrics.

## Features

- **Multi-Model Comparison**: Run identical tasks across GPT-5.4, Claude Sonnet 4.6, Gemini 3.1 Pro, Llama 4, or any model
- **YAML Task Suites**: Define benchmark tasks in simple YAML configs
- **Automated Metrics**: Latency (avg + P95), token counts, and rule-based quality scoring
- **Multiple Runs**: Run each task N times per model to get statistically meaningful data
- **Rich Terminal Output**: Color-coded ranking table with the winning model highlighted
- **HTML Reports**: Standalone HTML report with ranking table, bar charts, and per-task details
- **JSON Export**: Raw data export for further analysis

## Compatible API Providers

Works with any service that supports the OpenAI Chat Completions format:

| Provider | Base URL |
|----------|----------|
| OpenRouter | `https://openrouter.ai/api/v1` |
| ZenMux | `https://zenmux.com/api/v1` |
| OpenAI | `https://api.openai.com/v1` |
| Any OpenAI-compatible | `https://your-provider/v1` |

## Install

```bash
cd llm-bench
pip install -e ".[dev]"
```

## Setup

Copy `env.example` to `.env` and fill in your credentials:

```bash
cp env.example .env
```

| Variable | Description |
|----------|-------------|
| `API_KEY` | Your API key |
| `API_BASE_URL` | API base URL (e.g. `https://zenmux.com/api/v1`) |

## Usage

### Run a benchmark suite

```bash
llm-bench run examples/coding.yaml
```

### Override models

```bash
llm-bench run examples/coding.yaml --models gpt-5.4,claude-sonnet-4.6
```

### Set number of runs per model

```bash
llm-bench run examples/coding.yaml --runs 5
```

### Export JSON results

```bash
llm-bench run examples/coding.yaml -o results.json
```

### Generate HTML report

```bash
llm-bench run examples/coding.yaml --html report.html
```

### List available models

```bash
llm-bench models
```

## Suite Config Format

```yaml
suite: coding-benchmark
models:
  - gpt-5.4
  - claude-sonnet-4.6
  - gemini-3.1-pro
  - llama-4
runs_per_model: 3
tasks:
  - name: fizzbuzz
    prompt: "Write a Python function that prints FizzBuzz for numbers 1-100"
  - name: binary-search
    prompt: "Implement binary search in Python. Return the index or -1."
  - name: explain-recursion
    prompt: "Explain recursion to a beginner in 3 paragraphs"
```

## Architecture

```
llm-bench run suite.yaml
        │
        ▼
   ┌─────────────┐
   │ BenchRunner  │─── reads YAML suite config
   └──────┬──────┘
          │  for each (task × model × run):
          ▼
   ┌─────────────┐
   │  AIClient    │─── POST /chat/completions + timing
   └──────┬──────┘
          │  collect results
          ▼
   ┌─────────────┐
   │  Analyzer    │─── avg/p95 latency, tokens, quality score
   └──────┬──────┘
          │
          ▼
   ┌─────────────┐
   │  Reporter    │─── Rich table + JSON + HTML report
   └─────────────┘
```

### File Structure

```
src/llm_bench/
├── main.py       # CLI entry point (argparse)
├── client.py     # AI API client (httpx, OpenAI-compatible)
├── runner.py     # Benchmark execution: iterate tasks × models × runs
├── analyzer.py   # Statistics: latency, tokens, quality scoring
└── reporter.py   # Output: Rich terminal table + JSON + HTML report
```

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
