import unittest
from unittest.mock import MagicMock, patch

import wx

from albikirc.ui import main_frame


class MentionAndCloseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = wx.App.Get() or wx.App()

    def setUp(self):
        saver = patch.object(main_frame, "save")
        saver.start()
        self.addCleanup(saver.stop)
        self.frame = main_frame.MainFrame(None, settings={"nick": "saved"})
        self.addCleanup(self.frame.Destroy)
        self.frame.irc.nick = "al"
        self.frame.irc.part_channel = MagicMock()

    def test_mentions_use_current_whole_nick(self):
        for text in ("al: hi", "hi AL!", "ask al's friend"):
            self.assertTrue(self.frame._is_mention(text), text)
        for text in ("also", "pal", "al_ hi", "al[m] hi", "saved: hi",
                     "[activity] 1 joined (al)"):
            self.assertFalse(self.frame._is_mention(text), text)

    def test_closing_channel_parts_and_stays_closed(self):
        self.frame._chat_for_target("#a", select=True)
        self.frame._on_close_tab(None)
        self.frame.irc.part_channel.assert_called_once_with("#a")
        self.frame._on_irc_users("#a", [])
        self.assertNotIn("#a", self.frame._target_tabs)

    def test_closing_private_tab_does_not_part(self):
        self.frame._chat_for_target("bob", select=True)
        self.frame._on_close_tab(None)
        self.frame.irc.part_channel.assert_not_called()


if __name__ == "__main__":
    unittest.main()
