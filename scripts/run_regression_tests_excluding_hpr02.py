"""Run the regression suite while excluding the separately-gated HPR-02 red test.

HPR-02 is executed by its own Windows workflow step and must remain visibly
FAIL/BLOCKED until the runtime race is fixed. Excluding it here allows the
independent regression suite to report its own result without hiding or
weakening the dedicated HPR-02 qualification.
"""
from __future__ import annotations

import unittest


def flatten(suite: unittest.TestSuite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


def main() -> int:
    loader = unittest.TestLoader()
    discovered = loader.discover(start_dir="tests", pattern="test_*.py")
    tests = list(flatten(discovered))

    hpr02_module = "test_windows_hpr02_race"
    excluded = [
        test for test in tests
        if test.__class__.__module__.rsplit(".", 1)[-1] == hpr02_module
    ]
    selected = [
        test for test in tests
        if test.__class__.__module__.rsplit(".", 1)[-1] != hpr02_module
    ]

    print(
        f"Regression suite: selected={len(selected)}; "
        f"excluded={len(excluded)} ({hpr02_module}, run separately)"
    )
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(selected))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
