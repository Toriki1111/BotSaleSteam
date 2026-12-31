import unittest
from unittest.mock import patch

from main import main, select_deals
from steam_api import get_top_deals


class ResponseTests(unittest.TestCase):
    @patch("steam_api.requests.get")
    def test_error_object_is_not_a_deal_list(self, get):
        get.return_value.json.return_value = {"error": "unavailable"}
        with self.assertRaisesRegex(ValueError, "CheapShark"):
            get_top_deals()


def deal(savings):
    return dict(title="Game", steamAppID="10", normalPrice="10", salePrice="1", savings=savings)


class SelectionTests(unittest.TestCase):
    def test_threshold_is_inclusive(self):
        self.assertEqual(select_deals([deal("89.99"), deal("90")]), [deal("90")])

    def test_numeric_order_and_stable_ties(self):
        first = dict(deal("95"), title="First")
        second = dict(deal("95"), title="Second")
        self.assertEqual(select_deals([first, deal("100"), second]), [deal("100"), first, second])

    def test_bad_discounts_do_not_hide_valid_games(self):
        rows = [None, {}, deal(None), deal("invalid"), deal("NaN"), deal("inf"), deal(101)]
        self.assertEqual(select_deals(rows + [deal(91)]), [deal(91)])

    def test_incomplete_embeds_are_excluded(self):
        free = dict(deal(100), salePrice=0)
        for field in ("title", "steamAppID", "normalPrice", "salePrice"):
            with self.subTest(field=field):
                broken = deal(95)
                del broken[field]
                self.assertEqual(select_deals([broken, free]), [free])


@patch("main.send_to_discord")
@patch("main.get_top_deals")
class DeliveryTests(unittest.TestCase):
    def test_no_delivery_without_qualifying_deals(self, get, send):
        for rows in ([], [deal("80")]):
            get.return_value = rows
            main()
        send.assert_not_called()

    def test_one_delivery_of_ranked_matches(self, get, send):
        get.return_value = [deal(90), deal(70), None, deal(99)]
        main()
        send.assert_called_once_with([deal(99), deal(90)])
