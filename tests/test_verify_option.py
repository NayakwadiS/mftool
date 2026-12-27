"""Tests for the TLS-verification option on Mftool (issues #107, #108)."""
import unittest
from unittest.mock import patch

from mftool import Mftool


class TestVerifyOption(unittest.TestCase):
    def _mftool(self, **kwargs):
        # Constructing Mftool downloads the scheme codes; the option does not need that.
        with patch.object(Mftool, "get_scheme_codes", return_value={}):
            return Mftool(**kwargs)

    def test_verification_is_on_by_default(self):
        mf = self._mftool()
        self.assertTrue(mf._session.verify)

    def test_verification_can_be_turned_off(self):
        mf = self._mftool(verify=False)
        self.assertFalse(mf._session.verify)

    def test_httpx_calls_use_the_same_option(self):
        mf = self._mftool(verify=False)
        with patch("mftool.mftool.httpx.post") as post:
            post.return_value.json.return_value = {"data": []}
            mf._get_daily_scheme_performance("https://example.invalid/perf", "01-Jan-2026", 1, 1)
        self.assertFalse(post.call_args.kwargs["verify"])


if __name__ == "__main__":
    unittest.main()
