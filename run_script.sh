#!/bin/bash
set -e
echo "Running all tests..."
npx jest --json --outputFile=jest_results.json || true