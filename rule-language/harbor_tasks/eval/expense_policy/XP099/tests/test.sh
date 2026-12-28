#!/bin/sh
mkdir -p /logs/verifier
python3 /tests/grade.py > /logs/verifier/reward.txt 2>/dev/null || echo 0 > /logs/verifier/reward.txt
