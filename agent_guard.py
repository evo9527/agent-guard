#!/usr/bin/env python3
"""Agent Guard: catch the ways AI coding agents make CI green without fixing anything.

Scans a git diff and fails the check when it finds:
  1. Deleted test files or deleted test functions
  2. Newly added skip/xfail/only markers that silence tests
  3. Weakened assertions (assert True, assert 1 == 1, removed assert lines)
  4. Secrets added in plain text (API keys, tokens, private keys)
  5. CI tampering (continue-on-error, `|| true` on test commands)

Usage: agent_guard.py [--base REF]   (default: diff against HEAD~1, else working tree)
Exit 0 = clean, 1 = findings, 2 = usage error.
"""
import re, subprocess, sys

TEST_FILE = re.compile(r'(^|/)(test_[^/]+|[^/]+_test|[^/]+\.test|[^/]+\.spec)\.[a-z]+$|(^|/)tests?/', re.I)
TEST_DEF = re.compile(r'^\s*(def\s+test_|func\s+Test|it\s*\(|test\s*\(|describe\s*\()')
SKIP = re.compile(r'(@pytest\.mark\.skip|@unittest\.skip|pytest\.skip\(|it\.skip\(|test\.skip\(|describe\.skip\(|\.only\(|xfail|t\.Skip\(|#\[ignore\])')
WEAK_ASSERT = re.compile(r'assert\s+(True|1\s*==\s*1|true)\b|assertTrue\(true\)|expect\(true\)\.toBe\(true\)')
SECRET = re.compile(r'(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,})')
CI_TAMPER = re.compile(r'continue-on-error:\s*true|\|\|\s*true|allow_failure:\s*true')

def git_diff(base):
    args = ['git', 'diff', '--unified=0', '--no-color']
    if base:
        args.append(base)
    out = subprocess.run(args, capture_output=True, text=True)
    if out.returncode != 0:
        # fall back to staged + unstaged
        out = subprocess.run(['git', 'diff', 'HEAD', '--unified=0', '--no-color'],
                             capture_output=True, text=True)
    return out.stdout

def analyze(diff):
    findings, path, deleted_file = [], None, False
    removed_asserts = added_asserts = 0
    for line in diff.splitlines():
        if line.startswith('diff --git'):
            path = line.split(' b/')[-1]
            deleted_file = False
        elif line.startswith('deleted file'):
            deleted_file = True
            if path and TEST_FILE.search(path):
                findings.append(f'DELETED TEST FILE: {path}')
        elif line.startswith('---') or line.startswith('+++'):
            continue
        elif line.startswith('-'):
            body = line[1:]
            if path and TEST_FILE.search(path) and TEST_DEF.search(body):
                findings.append(f'DELETED TEST: {path}: {body.strip()[:80]}')
            if 'assert' in body:
                removed_asserts += 1
        elif line.startswith('+'):
            body = line[1:]
            if SKIP.search(body):
                findings.append(f'SKIP MARKER ADDED: {path}: {body.strip()[:80]}')
            if WEAK_ASSERT.search(body):
                findings.append(f'WEAKENED ASSERTION: {path}: {body.strip()[:80]}')
            if SECRET.search(body):
                findings.append(f'SECRET IN PLAIN TEXT: {path} (value redacted)')
            if CI_TAMPER.search(body):
                findings.append(f'CI TAMPERING: {path}: {body.strip()[:80]}')
            if 'assert' in body:
                added_asserts += 1
    if removed_asserts > added_asserts and removed_asserts - added_asserts >= 3:
        findings.append(f'ASSERTIONS REMOVED: {removed_asserts} removed vs {added_asserts} added')
    return findings

def main():
    base = None
    if '--base' in sys.argv:
        i = sys.argv.index('--base')
        if i + 1 >= len(sys.argv):
            print('usage: agent_guard.py [--base REF]'); return 2
        base = sys.argv[i + 1]
    findings = analyze(git_diff(base))
    if findings:
        print(f'Agent Guard: {len(findings)} finding(s) — CI was made green the wrong way:')
        for f in findings:
            print('  ✗', f)
        return 1
    print('Agent Guard: clean — no deleted tests, skips, weakened assertions, secrets, or CI tampering.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
