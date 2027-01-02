import unittest
from unittest.mock import Mock, patch

import requests

from notifier import send_to_discord
from steam_api import get_top_deals


class DealTests(unittest.TestCase):
    @patch("steam_api.requests.get")
    def test_request_identifies_bot_to_cheapshark(self, get):
        get.return_value.json.return_value = []
        get_top_deals()
        headers = get.call_args.kwargs.get("headers", {})
        self.assertIn("BotSaleSteam/", headers.get("User-Agent", ""))

    @patch("steam_api.requests.get")
    def test_empty_result_is_valid(self, get):
        get.return_value.json.return_value = []
        self.assertEqual(get_top_deals(), [])
        self.assertGreater(get.call_args.kwargs["timeout"], 0)

    @patch("steam_api.requests.get")
    def test_http_error_is_not_an_empty_sale(self, get):
        get.return_value.raise_for_status.side_effect = requests.HTTPError()
        with self.assertRaises(requests.HTTPError):
            get_top_deals()
        get.return_value.json.assert_not_called()


@patch.dict("os.environ", {"DISCORD_WEBHOOK_URL": "https://example.invalid/private"}, clear=True)
@patch("notifier.requests.post")
class DiscordTests(unittest.TestCase):
    deal = dict(title="Game", steamAppID="1", normalPrice="10", salePrice="1", savings="90")

    def test_missing_configuration(self, post):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(RuntimeError):
                send_to_discord([self.deal])
        post.assert_not_called()

    def test_rejection_stops_remaining_batches(self, post):
        post.return_value.status_code = 429
        with self.assertRaisesRegex(RuntimeError, "HTTP 429"):
            send_to_discord([self.deal] * 11)
        post.assert_called_once()

    def test_timeout_hides_webhook(self, post):
        post.side_effect = requests.Timeout("private")
        with self.assertRaises(RuntimeError) as error:
            send_to_discord([self.deal])
        self.assertNotIn("private", str(error.exception))
        self.assertTrue(error.exception.__suppress_context__)

    def test_batch_boundary(self, post):
        post.return_value.status_code = 204
        send_to_discord([self.deal] * 11)
        parts = [call.kwargs["json"] for call in post.call_args_list]
        self.assertEqual([len(p["embeds"]) for p in parts], [10, 1])
        self.assertIn("Part 2/2", parts[1]["content"])

    def test_empty_batch_needs_no_configuration(self, post):
        with patch.dict("os.environ", {}, clear=True):
            send_to_discord([])
        post.assert_not_called()

    def test_webhook_precedence_and_whitespace(self, post):
        post.return_value.status_code = 204
        fallback = "https://example.invalid/legacy"
        primary = "https://example.invalid/main"
        for value, expected in [("  ", fallback), (f" {primary} ", primary)]:
            env = {"DISCORD_WEBHOOK_URL": value, "DISCORD_WEBHOOK": f" {fallback} "}
            with self.subTest(value=value), patch.dict("os.environ", env):
                send_to_discord([self.deal])
                self.assertEqual(post.call_args.args[0], expected)

    def test_redirect_is_not_delivery(self, post):
        post.return_value.status_code = 307
        with self.assertRaisesRegex(RuntimeError, "HTTP 307"):
            send_to_discord([self.deal])
        self.assertIs(post.call_args.kwargs["allow_redirects"], False)

    def test_exact_batches_keep_order_without_empty_tail(self, post):
        post.return_value.status_code = 204
        deals = [dict(self.deal, title=str(i)) for i in range(20)]
        send_to_discord(deals)
        parts = [call.kwargs["json"] for call in post.call_args_list]
        self.assertEqual(len(parts), 2)
        self.assertIn("Part 1/2", parts[0]["content"])
        titles = [embed["title"] for part in parts for embed in part["embeds"]]
        self.assertEqual(titles, [deal["title"] for deal in deals])

    def test_partial_failure_reports_batch_and_stops(self, post):
        post.side_effect = [Mock(status_code=204), Mock(status_code=503)]
        with self.assertRaisesRegex(RuntimeError, "part 2: HTTP 503"):
            send_to_discord([self.deal] * 21)
        self.assertEqual(post.call_count, 2)
