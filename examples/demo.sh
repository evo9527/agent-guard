#!/bin/sh
# Demo: an agent "fixes" a failing refund test by skipping it and weakening
# the assertion. Agent Guard catches both and fails the check.
set -e
ROOT=${1:-$(cd "$(dirname "$0")/.." && pwd)}
DEMO=$(mktemp -d)
cd "$DEMO"
git init -q && git config user.email demo@example.com && git config user.name demo
mkdir tests
printf 'def test_refund():\n    assert refund(10) == 10\n' > tests/test_pay.py
git add -A && git commit -qm "add refund test"
printf '@pytest.mark.skip(reason="flaky")\ndef test_refund():\n    assert True\n' > tests/test_pay.py
git add -A && git commit -qm "fix failing test"
python3 "$ROOT/agent_guard.py" --base HEAD~1 || echo "check failed as expected (exit $?)"
