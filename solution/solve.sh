#!/bin/bash
set -euo pipefail

# Run the analyzer to generate output.json
# Use python3 directly to avoid shebang line issues with Windows line endings
python3 /app/analyze.py /app/access.log /app/output.json