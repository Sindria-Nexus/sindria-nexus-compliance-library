"""Tests for scripts/check_links.py (Pass 6 security review fixes).

Stdlib unittest only, no network (the self-test path is network-free;
the flag-validation tests invoke main() with --self-test).
Run from the package root::

    python3 -m unittest tests.test_check_links -v
"""

import sys
import unittest
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = PKG_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import check_links  # noqa: E402


class TestCheckOnePrivateLiteral(unittest.TestCase):
    def test_private_ip_literal_is_refused_without_a_request(self):
        # M-1 (Pass 6 security review): a private literal in the URL
        # is refused before any request is issued.
        for url in ("http://127.0.0.1/x", "http://10.0.0.5/",
                    "http://169.254.169.254/latest/meta-data/"):
            out = check_links.check_one(url, timeout=5)
            self.assertEqual(out[0], url)
            self.assertIsNone(out[1])
            self.assertEqual(out[2], "BLOCKED")
            self.assertIn("not a public address", out[3])


class TestFlagValidation(unittest.TestCase):
    def test_workers_zero_is_rejected(self):
        # L-10 (Pass 6 security review): unvalidated flags used to
        # raise uncaught ValueErrors at run time.
        with self.assertRaises(SystemExit) as ctx:
            check_links.main(["--workers", "0", "--self-test"])
        self.assertEqual(ctx.exception.code, 2)

    def test_workers_over_64_is_rejected(self):
        with self.assertRaises(SystemExit) as ctx:
            check_links.main(["--workers", "65", "--self-test"])
        self.assertEqual(ctx.exception.code, 2)

    def test_negative_timeout_is_rejected(self):
        with self.assertRaises(SystemExit) as ctx:
            check_links.main(["--timeout", "-5", "--self-test"])
        self.assertEqual(ctx.exception.code, 2)

    def test_valid_flags_and_self_test_pass(self):
        self.assertEqual(
            check_links.main(["--workers", "1", "--timeout", "5",
                              "--self-test"]),
            0)


if __name__ == "__main__":
    unittest.main()
