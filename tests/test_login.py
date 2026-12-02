import unittest
from unittest.mock import MagicMock, patch

import wx

from albikirc.irc_client import IRCClient
from albikirc.ui import main_frame
from albikirc.ui.connect_dialog import ConnectDialog


class NickInUseTests(unittest.TestCase):
    def setUp(self):
        self.client = IRCClient()
        self.client.nick = self.client._requested_nick = "alice"
        self.client._send_raw = MagicMock()
        self.client.disconnect = MagicMock()

    def refuse(self):
        self.client._handle_line(f":srv 433 * {self.client.nick} :Nickname is already in use")

    def test_retries_then_gives_up(self):
        for _ in range(6):
            self.refuse()
        sent = [c.args[0] for c in self.client._send_raw.call_args_list]
        self.assertEqual(sent, [f"NICK {n}" for n in (
            "alice_", "alice__", "alice___", "alice4", "alice5", "alice6")])
        self.client.disconnect.assert_not_called()
        self.refuse()
        self.client.disconnect.assert_called_once_with()

    def test_refused_change_after_welcome_keeps_nick(self):
        self.client._handle_line(":srv 001 alice :Welcome")
        self.client._handle_line(":srv 433 alice bob :Nickname is already in use")
        self.assertEqual(self.client.nick, "alice")
        self.client._send_raw.assert_not_called()

    def test_welcome_sets_actual_nick(self):
        self.client._handle_line(":srv 001 alic :Welcome")
        self.assertEqual(self.client.nick, "alic")


class SavedSaslTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = wx.App.Get() or wx.App()

    def connect(self, password):
        server = {"host": "irc.example", "port": 6697, "nick": "alice", "sasl_enabled": True}
        saver = patch.object(main_frame, "save")
        saver.start()
        self.addCleanup(saver.stop)
        frame = main_frame.MainFrame(None, settings={"servers": [server]})
        self.addCleanup(frame.Destroy)
        frame.irc.connect = MagicMock()
        frame._prompt_sasl_password = MagicMock(return_value=password)
        with patch.object(main_frame, "SavedServersDialog") as dialog:
            dialog.return_value.ShowModal.return_value = wx.ID_OK
            dialog.return_value.selected = server
            dialog.return_value._servers = [server]
            frame._on_connect_saved(None)
        frame._prompt_sasl_password.assert_called_once_with("alice", "irc.example")
        self.assertNotIn("sasl_password", frame.settings["servers"][0])
        return frame

    def test_prompted_password_is_used(self):
        frame = self.connect("secret")
        self.assertEqual(frame.irc.sasl_password, "secret")
        frame.irc.connect.assert_called_once()

    def test_cancel_does_not_connect(self):
        self.connect("").irc.connect.assert_not_called()


class ConnectDefaultsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = wx.App.Get() or wx.App()

    def setUp(self):
        self.dialog = ConnectDialog(None)
        self.addCleanup(self.dialog.Destroy)

    def toggle(self, value):
        box = self.dialog.tls_checkbox
        box.SetValue(value)
        event = wx.CommandEvent(wx.wxEVT_CHECKBOX, box.GetId())
        event.SetEventObject(box)
        box.GetEventHandler().ProcessEvent(event)

    def test_tls_is_default_but_optional(self):
        self.assertEqual((self.dialog.use_tls, self.dialog.port), (True, 6697))
        self.toggle(False)
        self.assertEqual((self.dialog.use_tls, self.dialog.port), (False, 6667))
        self.toggle(True)
        self.assertEqual(self.dialog.port, 6697)

    def test_custom_port_is_kept(self):
        self.dialog.port_ctrl.SetValue(7000)
        self.toggle(False)
        self.assertEqual(self.dialog.port, 7000)


if __name__ == "__main__":
    unittest.main()
