from llm_bench.runner import BenchResult
from llm_bench.analyzer import analyze, _quality_score, _percentile


class TestQualityScore:
    def test_good_output_with_code(self):
        output = "Here's the solution:\n```python\ndef fizzbuzz():\n  pass\n```\n" + "x" * 100
        score = _quality_score(output)
        assert score >= 6.0

    def test_short_output(self):
        score = _quality_score("ok")
        assert score < 5.0

    def test_structured_output(self):
        output = "- point 1\n- point 2\n- point 3\n" + "x" * 100
        score = _quality_score(output)
        assert score >= 5.0


class TestPercentile:
    def test_p95_single(self):
        assert _percentile([100.0], 95) == 100.0

    def test_p95_multiple(self):
        values = [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0]
        p95 = _percentile(values, 95)
        assert 90.0 <= p95 <= 100.0

    def test_empty(self):
        assert _percentile([], 95) == 0.0


class TestAnalyze:
    def test_ranking(self):
        results = [
            BenchResult(task="t1", model="fast", run_index=0, output="```python\ndef f():\n  pass\n```\n" + "x" * 200, latency_ms=50.0, prompt_tokens=10, completion_tokens=30),
            BenchResult(task="t1", model="fast", run_index=1, output="```python\ndef f():\n  pass\n```\n" + "x" * 200, latency_ms=60.0, prompt_tokens=10, completion_tokens=30),
            BenchResult(task="t1", model="slow", run_index=0, output="short", latency_ms=500.0, prompt_tokens=10, completion_tokens=5),
            BenchResult(task="t1", model="slow", run_index=1, output="short", latency_ms=600.0, prompt_tokens=10, completion_tokens=5),
        ]
        stats = analyze(results)
        assert len(stats) == 2
        assert stats[0].model == "fast"
        assert stats[0].rank == 1
        assert stats[1].rank == 2
        assert stats[0].avg_latency_ms < stats[1].avg_latency_ms

    def test_total_runs(self):
        results = [
            BenchResult(task="t", model="m", run_index=i, output="x" * 100, latency_ms=10.0, prompt_tokens=5, completion_tokens=10)
            for i in range(5)
        ]
        stats = analyze(results)
        assert stats[0].total_runs == 5
