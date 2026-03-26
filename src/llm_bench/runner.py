from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .client import AIClient, ChatMessage


@dataclass
class TaskConfig:
    name: str
    prompt: str
    expected_output: str = ""


@dataclass
class SuiteConfig:
    suite: str
    models: list[str]
    tasks: list[TaskConfig]
    runs_per_model: int = 3


@dataclass
class BenchResult:
    task: str
    model: str
    run_index: int
    output: str
    latency_ms: float
    prompt_tokens: int = 0
    completion_tokens: int = 0


def load_suite(path: str | Path) -> SuiteConfig:
    with open(path) as f:
        raw = yaml.safe_load(f)
    tasks = [
        TaskConfig(
            name=t.get("name", "unnamed"),
            prompt=t.get("prompt", ""),
            expected_output=t.get("expected_output", ""),
        )
        for t in raw.get("tasks", [])
    ]
    return SuiteConfig(
        suite=raw.get("suite", "unnamed"),
        models=raw.get("models", []),
        tasks=tasks,
        runs_per_model=raw.get("runs_per_model", 3),
    )


class BenchRunner:
    def __init__(self, client: AIClient):
        self.client = client

    def run(self, suite: SuiteConfig, model_override: list[str] | None = None, runs_override: int | None = None) -> list[BenchResult]:
        models = model_override or suite.models
        runs = runs_override or suite.runs_per_model
        results: list[BenchResult] = []

        for task in suite.tasks:
            for model in models:
                for i in range(runs):
                    messages = [ChatMessage(role="user", content=task.prompt)]
                    start = time.perf_counter()
                    resp = self.client.chat(model, messages)
                    elapsed = (time.perf_counter() - start) * 1000

                    results.append(BenchResult(
                        task=task.name,
                        model=model,
                        run_index=i,
                        output=resp.content,
                        latency_ms=round(elapsed, 2),
                        prompt_tokens=resp.prompt_tokens,
                        completion_tokens=resp.completion_tokens,
                    ))

        return results
