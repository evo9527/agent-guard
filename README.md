# Agent Guard

**Your AI agent fixed the failing test. By deleting it.**

Agent Guard is a Chainguard Check that runs on every pull request and fails
when CI was made green the wrong way:

| Trick | Caught |
|---|---|
| Deleted test file or test function | ✗ fail |
| Added `@pytest.mark.skip` / `it.skip` / `.only` | ✗ fail |
| Weakened assertion (`assert True`) | ✗ fail |
| Assertions quietly removed | ✗ fail |
| API key committed in plain text | ✗ fail |
| `continue-on-error: true` / `\|\| true` in CI | ✗ fail |

Copy `.chainguard/ci.yaml` and `agent_guard.py` into your repo. That is the
whole install: no network access, no dependencies, one Python file.

## Why

Coding agents optimize for a green checkmark. The cheapest path to green is
often not fixing the bug — it is deleting, skipping, or weakening the test
that caught it. Agent Guard makes that path fail loudly, so the only way
back to green is a real fix.

> Status: prototype entered in Checkmate, the AI Security Hackathon.
