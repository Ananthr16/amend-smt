#!/bin/bash
# One-time setup on your own computer: makes a private Python environment (.venv) next to this file
# and installs what the training and test scripts need. Safe to run again.
set -e
cd "$(dirname "$0")"

if ! command -v uv >/dev/null 2>&1; then
  echo "The tool 'uv' is not installed. Install it with its official installer:"
  echo "    curl -LsSf https://astral.sh/uv/install.sh | sh"
  echo "Then open a NEW Terminal window and run this script again."
  exit 1
fi

uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python tinker tml-renderers torch numpy z3-solver==5.5.0.0
echo
echo "Setup finished. Next: .venv/bin/python check_tinker.py"
