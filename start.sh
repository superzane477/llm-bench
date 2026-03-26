#!/bin/bash
set -e

if [ ! -d ".venv" ]; then
  echo "Run build.sh first"
  exit 1
fi

source .venv/bin/activate
llm-bench run examples/coding.yaml --html report.html
