import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import wx

from albikirc.ui import main_frame
from albikirc.ui.saved_servers_dialog import SavedServersDialog


class ServersAndSoundsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = wx.App.Get() or wx.App()

    def setUp(self):
        saver = patch.object(main_frame, "save")
        saver.start()
        self.addCleanup(saver.stop)
        self.frame = main_frame.MainFrame(None, settings={"sounds": {"enabled": True}})
        self.addCleanup(self.frame.Destroy)

    def test_import_keeps_settings_but_not_passwords(self):
        server = {
            "name": "x", "host": "irc.example", "port": 6697, "use_tls": True,
            "nick": "a", "real_name": "A", "sasl_enabled": True, "sasl_username": "u",
            "tls_client_certfile": "c.pem", "tls_client_keyfile": "k.pem",
            "tcp_keepalive": False,
        }
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "servers.json"
            path.write_text(json.dumps([{**server, "sasl_password": "secret"}]))
            with patch.object(main_frame.wx, "FileDialog") as dialog:
                opened = dialog.return_value.__enter__.return_value
                opened.ShowModal.return_value = wx.ID_OK
                opened.GetPath.return_value = str(path)
                self.frame._on_import_servers(None)
        self.assertEqual(self.frame.settings["servers"], [server])

    def test_removal_needs_confirmation(self):
        dialog = SavedServersDialog(None, [{"host": "irc.example"}])
        self.addCleanup(dialog.Destroy)
        dialog.listbox.SetSelection(0)
        dialog._confirm_remove = MagicMock(return_value=False)
        dialog._on_remove(None)
        self.assertEqual(len(dialog._servers), 1)
        dialog._confirm_remove.return_value = True
        dialog._on_remove(None)
        self.assertEqual(dialog._servers, [])

    def test_bad_sound_is_reported_once_and_sounds_stay_on(self):
        self.frame._on_irc_status = MagicMock()
        self.frame._play_sound("")
        self.frame._play_sound("/missing/nothing.wav")
        self.frame._play_sound("/missing/nothing.wav")
        self.frame._on_irc_status.assert_called_once()
        self.assertTrue(self.frame.settings["sounds"]["enabled"])


if __name__ == "__main__":
    unittest.main()
