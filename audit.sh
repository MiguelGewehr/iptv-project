#!/usr/bin/env bash
set -euo pipefail
cd /app

echo "Applying test patch..."
git apply test_patch.diff

echo "Running BEFORE..."
bash run_script.sh 1> stdout.txt 2> stderr.txt || true
python3 parsing.py stdout.txt stderr.txt before.json

echo "Applying golden patch..."
git apply golden_patch.diff

echo "Running AFTER..."
bash run_script.sh 1> stdout.txt 2> stderr.txt || true
python3 parsing.py stdout.txt stderr.txt after.json

echo "Finalizing..."
python3 -c "
import json
with open('before.json') as f: b = {t['name']: t['status'] for t in json.load(f)['tests']}
with open('after.json') as f: a = {t['name']: t['status'] for t in json.load(f)['tests']}
f2p = [n for n in b if b[n] == 'FAILED' and a.get(n) == 'PASSED']
print(f'{len(f2p)} test(s) went from FAILED to PASSED.')
"