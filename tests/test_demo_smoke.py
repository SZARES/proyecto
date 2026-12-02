import unittest
from http.client import RemoteDisconnected
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from scripts.demo_smoke import wait_for


class TestSmokeReadiness(unittest.TestCase):
    @patch("scripts.demo_smoke.sleep")
    def test_tolerates_a_transient_disconnect(self, sleep):
        probe = Mock(side_effect=[RemoteDisconnected(), True])
        self.assertTrue(wait_for("Grafana", probe))
        self.assertEqual(probe.call_count, 2)
        sleep.assert_called_once_with(1)

    def test_does_not_hide_an_authentication_failure(self):
        probe = Mock(side_effect=HTTPError("http://127.0.0.1:3000/", 401, "Unauthorized", {}, None))
        with self.assertRaises(HTTPError) as caught:
            wait_for("Grafana", probe)
        self.assertEqual(caught.exception.code, 401)
        probe.assert_called_once()
