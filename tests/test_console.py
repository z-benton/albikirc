import unittest
from unittest.mock import MagicMock

from albikirc.irc_client import IRCClient


class ConsoleOutputTests(unittest.TestCase):
    def setUp(self):
        self.client = IRCClient()
        self.client.nick = "me"
        self.client._send_raw = MagicMock()
        self.status = MagicMock()
        self.client._emit_status = self.status
        self.client._emit_message = MagicMock()

    def lines(self, *received):
        for line in received:
            self.client._handle_line(line)
        return [c.args[0] for c in self.status.call_args_list]

    def test_routine_traffic_is_quiet(self):
        self.assertEqual(self.lines(
            "PING :x", ":srv PONG srv :x", ":a!u@h PRIVMSG #c :hi",
            ":srv 005 me CASEMAPPING=ascii :are supported",
        ), [])

    def test_errors_and_other_replies_stay_visible(self):
        self.assertEqual(self.lines(
            ":srv 473 me #c :Cannot join channel (+i)",
            ":op!u@h MODE #c +o me",
            "ERROR :Closing link",
        ), [
            "Server: #c Cannot join channel (+i)",
            "Server: op MODE #c +o me",
            "Server: ERROR Closing link",
        ])

    def test_raw_view_shows_each_line_once(self):
        self.client.show_raw_lines = True
        line = ":srv 473 me #c :Cannot join channel (+i)"
        self.assertEqual(self.lines(line), [f"<- {line}"])


if __name__ == "__main__":
    unittest.main()
