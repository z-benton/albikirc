import unittest
from unittest.mock import MagicMock, patch

import wx

from albikirc.event_bus import event_bus
from albikirc.irc_client import IRCClient
from albikirc.ui import main_frame


class TabAndCommandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = wx.App.Get() or wx.App()

    def setUp(self):
        saver = patch.object(main_frame, "save")
        saver.start()
        self.addCleanup(saver.stop)
        self.frame = main_frame.MainFrame(None, settings={})
        self.addCleanup(self.frame.Destroy)
        self.frame.irc.nick = "me"
        self.frame.irc.join_channel = MagicMock()
        self.frame.irc.part_channel = MagicMock()

    def tabs(self):
        book = self.frame.notebook
        return [book.GetPageText(i) for i in range(book.GetPageCount())]

    def selected(self):
        return self.frame.notebook.GetPageText(self.frame.notebook.GetSelection())

    def test_server_traffic_does_not_switch_tabs(self):
        self.frame._chat_for_target("#a", select=True)
        self.frame._on_irc_message("me", "carol", "hi")
        self.frame._on_irc_users("#b", ["dave"])
        self.assertEqual(self.selected(), "#a")
        self.assertEqual(self.tabs(), ["Console", "#a", "carol", "#b"])

    def test_private_action_goes_to_sender_tab(self):
        client = IRCClient()
        client.nick = "me"
        events = []

        def record(**event):
            events.append(event)

        event_bus.subscribe("irc.message", record)
        self.addCleanup(event_bus.unsubscribe, "irc.message", record)
        client._handle_line(":bob!u@h PRIVMSG me :\x01ACTION waves\x01")
        self.frame._on_irc_message(**events[0])
        self.assertEqual(self.tabs(), ["Console", "bob"])
        text = self.frame._chat_for_target("bob").transcript.GetValue()
        self.assertIn("* bob waves", text)

    def test_join_separates_key_and_adds_prefix(self):
        self.frame._handle_slash_join("Console", None, "c secret")
        self.frame.irc.join_channel.assert_called_once_with("#c", "secret")
        self.assertEqual(self.selected(), "#c")

    def test_part_forms(self):
        for target, arg, expected in (
            ("#a", "", ("#a", "")),
            ("#a", "see you", ("#a", "see you")),
            ("#a", "#b", ("#b", "")),
            ("Console", "#b see you", ("#b", "see you")),
        ):
            with self.subTest(target=target, arg=arg):
                self.frame.irc.part_channel.reset_mock()
                self.frame._handle_slash_part(target, None, arg)
                self.frame.irc.part_channel.assert_called_once_with(*expected)

    def test_part_outside_channel_does_not_send(self):
        self.frame._handle_slash_part("Console", None, "bye")
        self.frame.irc.part_channel.assert_not_called()


if __name__ == "__main__":
    unittest.main()
