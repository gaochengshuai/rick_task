#!/bin/bash
set -euo pipefail

# Run the tests
if pytest /tests/test_outputs.py; then
    # Tests passed, write reward = 1.0
    mkdir -p /logs/verifier
    echo "1.0" > /logs/verifier/reward.txt
else
    # Tests failed, write reward = 0.0
    mkdir -p /logs/verifier
    echo "0.0" > /logs/verifier/reward.txt
fi
