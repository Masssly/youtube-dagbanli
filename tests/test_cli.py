import tempfile
import unittest
from pathlib import Path
from unittest import mock

import youtube_dagbanli as ydl
from youtube_dagbanli import channel_slug, normalise_url


class ChannelUrlTests(unittest.TestCase):
    def test_handle_url_gets_videos_tab(self):
        self.assertEqual(
            normalise_url("https://www.youtube.com/@learndagbani9379"),
            "https://www.youtube.com/@learndagbani9379/videos",
        )

    def test_existing_videos_url_is_preserved(self):
        self.assertEqual(
            normalise_url("https://www.youtube.com/@learndagbani9379/videos"),
            "https://www.youtube.com/@learndagbani9379/videos",
        )

    def test_bare_handle_is_accepted(self):
        self.assertEqual(
            normalise_url("@learndagbani9379"),
            "https://www.youtube.com/@learndagbani9379/videos",
        )

    def test_channel_slug_is_safe(self):
        self.assertEqual(channel_slug("https://www.youtube.com/@learn.dagbani/videos"), "learn.dagbani")

    def test_non_youtube_url_is_rejected(self):
        with self.assertRaises(ValueError):
            normalise_url("https://example.com/channel")


class SyncHelperTests(unittest.TestCase):
    def test_output_template_trims_by_bytes(self):
        self.assertIn(".150B", ydl.OUTPUT_TEMPLATE)
        self.assertTrue(ydl.OUTPUT_TEMPLATE.endswith("[%(id)s].%(ext)s"))

    def test_existing_mp3_goes_into_audio_archive_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "chan"
            folder.mkdir()
            (folder / "Some film [UUML6h9Ghe0].mp3").touch()
            (folder / "Other [abcdefghijk].mp4").touch()
            archive = Path(tmp) / "audio-archive.txt"
            archive.write_text("youtube zzzzzzzzzzz\n", encoding="utf-8")
            with mock.patch.object(ydl, "AUDIO_ARCHIVE_FILE", archive):
                self.assertEqual(ydl.mark_audio_done(folder), 1)
                self.assertEqual(ydl.mark_audio_done(folder), 0)
            self.assertEqual(archive.read_text(encoding="utf-8").splitlines(),
                             ["youtube zzzzzzzzzzz", "youtube UUML6h9Ghe0"])

    def test_js_runtime_args(self):
        self.assertEqual(ydl.js_runtime_args({"js_runtime": "none"}), [])
        self.assertEqual(ydl.js_runtime_args({"js_runtime": "node:/x/node"}), ["--js-runtimes", "node:/x/node"])
        with mock.patch.object(ydl.shutil, "which", lambda name: "/usr/bin/node" if name == "node" else None):
            self.assertEqual(ydl.js_runtime_args({}), ["--js-runtimes", "node"])
        with mock.patch.object(ydl.shutil, "which", lambda name: "/usr/bin/deno"):
            self.assertEqual(ydl.js_runtime_args({}), [])


if __name__ == "__main__":
    unittest.main()
