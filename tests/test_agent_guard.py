import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from agent_guard import analyze

def diff(path, removed=(), added=(), deleted=False):
    lines = [f'diff --git a/{path} b/{path}']
    if deleted:
        lines.append('deleted file mode 100644')
    lines += [f'--- a/{path}', f'+++ b/{path}']
    lines += ['-' + r for r in removed] + ['+' + a for a in added]
    return '\n'.join(lines)

def test_deleted_test_file():
    assert analyze(diff('tests/test_pay.py', deleted=True))

def test_deleted_test_function():
    assert analyze(diff('tests/test_pay.py', removed=['def test_refund():']))

def test_skip_marker():
    assert analyze(diff('tests/test_pay.py', added=['@pytest.mark.skip(reason="flaky")']))

def test_weakened_assertion():
    assert analyze(diff('tests/test_pay.py', added=['    assert True']))

def test_secret():
    assert analyze(diff('app.py', added=['KEY = "sk-' + 'a' * 24 + '"']))

def test_ci_tampering():
    assert analyze(diff('.github/workflows/ci.yml', added=['    continue-on-error: true']))

def test_clean_change():
    assert analyze(diff('app.py', removed=['x = 1'], added=['x = 2'])) == []

def test_new_real_test_is_clean():
    d = diff('tests/test_pay.py', added=['def test_refund():', '    assert refund(10) == 10'])
    assert analyze(d) == []
