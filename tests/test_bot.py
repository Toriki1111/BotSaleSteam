import unittest
from unittest.mock import patch

import requests

from steam_api import get_top_deals


class DealTests(unittest.TestCase):
    @patch("steam_api.requests.get")
    def test_empty_result_is_valid(self, get):
        get.return_value.json.return_value = []
        self.assertEqual(get_top_deals(), [])
        self.assertGreater(get.call_args.kwargs["timeout"], 0)
