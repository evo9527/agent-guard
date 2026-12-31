#!/usr/bin/env python3
"""Run the test suite without pytest (plain asserts, zero dependencies)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_agent_guard as t

fns = [getattr(t, n) for n in sorted(dir(t)) if n.startswith("test_")]
for fn in fns:
    fn()
    print("ok", fn.__name__)
print(len(fns), "passed")
