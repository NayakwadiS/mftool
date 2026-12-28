"""Tests for the scheme names Mftool builds from AMFI's NAVAll file (issue #135)."""
import unittest
from unittest.mock import patch

from mftool import Mftool

# Two rows from AMFI's NAVAll.txt as it is served now. AMFI splits the plan out
# of the scheme name into its own column, so the name alone no longer says
# whether a scheme is the Direct or the Regular plan.
NAV_ALL = """Scheme Code;ISIN Div Payout/ ISIN Growth;ISIN Div Reinvestment;Scheme Name;Plan;Option;Net Asset Value;Date
122639;INF879O01027;-;Parag Parikh Flexi Cap Fund;Direct Plan;Growth;95.6431;24-Dec-2026
122640;INF879O01035;-;Parag Parikh Flexi Cap Fund;Regular Plan;Growth;92.7134;24-Dec-2026
153964;-;INF879O01308;Parag Parikh Flexi Cap Fund;Direct Plan;Monthly IDCW Payout;95.6431;24-Dec-2026
100001;INF000000011;-;An Old Fund Without A Plan;;Growth;10.5000;24-Dec-2026
"""


class _Response:
    """The little of requests.Response that get_scheme_codes touches."""

    text = NAV_ALL


class TestSchemeNames(unittest.TestCase):
    def setUp(self):
        # Constructing Mftool downloads the scheme codes; these tests do not
        # need that call, and they stub the download they do exercise.
        with patch.object(Mftool, "get_scheme_codes", return_value={}):
            self.mf = Mftool()

    def _names(self):
        with patch.object(self.mf._session, "get", return_value=_Response()):
            return self.mf.get_scheme_codes()

    def test_the_plan_is_part_of_the_scheme_name(self):
        names = self._names()
        self.assertEqual(names["122639"], "Parag Parikh Flexi Cap Fund - Direct Plan - Growth")
        self.assertEqual(names["122640"], "Parag Parikh Flexi Cap Fund - Regular Plan - Growth")

    def test_the_option_is_kept_in_full(self):
        self.assertEqual(
            self._names()["153964"],
            "Parag Parikh Flexi Cap Fund - Direct Plan - Monthly IDCW Payout",
        )

    def test_a_row_without_a_plan_gets_no_empty_dash(self):
        # About a third of AMFI's rows leave the plan column empty.
        self.assertEqual(self._names()["100001"], "An Old Fund Without A Plan - Growth")

    def test_direct_and_regular_are_told_apart(self):
        names = self._names()
        self.assertIn("Direct Plan", names["122639"])
        self.assertIn("Regular Plan", names["122640"])
        self.assertNotEqual(names["122639"], names["122640"])


if __name__ == "__main__":
    unittest.main()
