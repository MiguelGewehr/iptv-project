import dataclasses
import json
import sys
from enum import Enum
from pathlib import Path
from typing import List

class TestStatus(Enum):
    PASSED = 1
    FAILED = 2
    SKIPPED = 3
    ERROR = 4

@dataclasses.dataclass
class TestResult:
    name: str
    status: TestStatus

def parse_test_output(stdout_content: str, stderr_content: str) -> List[TestResult]:
    results = []
    jest_json_path = Path("jest_results.json")
    
    test_names = [
        "should run the CLI and initialize the testing process",
        "should accept the --timeout flag",
        "should accept the --parallel flag",
        "should exit with an error if --fix flag is used on broken streams"
    ]

    if not jest_json_path.exists():
        return [TestResult(name=n, status=TestStatus.FAILED) for n in test_names]

    try:
        with open(jest_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        for suite in data.get('testResults', []):
            for assertion in suite.get('assertionResults', []):
                name = assertion.get('title', 'Unknown')
                status_str = assertion.get('status', '')
                status = TestStatus.PASSED if status_str == 'passed' else TestStatus.FAILED
                results.append(TestResult(name=name, status=status))
    except Exception:
        return [TestResult(name=n, status=TestStatus.FAILED) for n in test_names]
    
    return results

def export_to_json(results: List[TestResult], output_path: Path) -> None:
    json_results = {'tests': [{'name': r.name, 'status': r.status.name} for r in results]}
    with open(output_path, 'w') as f:
        json.dump(json_results, f, indent=2)

def main(stdout_p: Path, stderr_p: Path, output_p: Path) -> None:
    with open(stdout_p) as f: stdout = f.read()
    with open(stderr_p) as f: stderr = f.read()
    results = parse_test_output(stdout, stderr)
    export_to_json(results, output_p)

if __name__ == '__main__':
    if len(sys.argv) == 4:
        main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))