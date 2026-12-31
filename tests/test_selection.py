import unittest
from unittest.mock import patch

from steam_api import get_top_deals


class ResponseTests(unittest.TestCase):
    @patch("steam_api.requests.get")
    def test_error_object_is_not_a_deal_list(self, get):
        get.return_value.json.return_value = {"error": "unavailable"}
        with self.assertRaisesRegex(ValueError, "CheapShark"):
            get_top_deals()
