"""Offline checks that the download tool refuses what it should. No network needed."""
import io, json, os, runpy, sys, tempfile, unittest
from pathlib import Path

SERVER = Path(__file__).parents[1] / "legal-sources" / "server.py"
CC = "https://creativecommons.org/licenses/by-nc/4.0/"
PD = "http://creativecommons.org/publicdomain/mark/1.0/"
ITEMS = {
    "good-music": {"title": "Good", "collection": ["netlabels"], "licenseurl": CC},
    "no-licence": {"title": "None", "collection": ["netlabels"]},
    "good-tv": {"title": "Old Show", "collection": "classic_tv", "licenseurl": PD},
    "cc-tv": {"title": "Not PD", "collection": ["classic_tv"], "licenseurl": CC},
    "stream": {"title": "Stream", "collection": ["etree", "stream_only"]},
}

class Downloads(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        os.environ["WATCH_DIR"] = self.dir.name
        stdin, sys.stdin = sys.stdin, io.StringIO("")
        self.addCleanup(setattr, sys, "stdin", stdin)
        self.download = runpy.run_path(str(SERVER))["download"]
        self.torrent = b"d4:infod4:name1:xee"
        self.download.__globals__["get"] = self.fake_get

    def fake_get(self, url, limit=0):
        if url.endswith(".torrent"):
            return self.torrent
        return json.dumps({"metadata": ITEMS.get(url.rsplit("/", 1)[1], {})}).encode()

    def refused(self, kind, item):
        with self.assertRaises(ValueError):
            self.download(kind, item)
        self.assertEqual([p for p in Path(self.dir.name).rglob("*") if p.is_file()], [])

    def test_allowed(self):
        self.download("music", "good-music")
        self.download("tv", "good-tv")
        self.assertTrue((Path(self.dir.name) / "music" / "good-music_archive.torrent").exists())
        self.assertTrue((Path(self.dir.name) / "tv" / "good-tv_archive.torrent").exists())

    def test_missing_licence(self): self.refused("music", "no-licence")
    def test_tv_must_be_public_domain(self): self.refused("tv", "cc-tv")
    def test_wrong_collection(self): self.refused("movies", "good-music")
    def test_streaming_only(self): self.refused("concerts", "stream")
    def test_unknown_item(self): self.refused("music", "missing")
    def test_not_an_item_id(self):
        for bad in ("../etc", "https://example.com/x.torrent", "magnet:?xt=urn:btih:0", ""):
            self.refused("music", bad)
    def test_not_a_torrent(self):
        self.torrent = b"<html>"
        self.refused("music", "good-music")

if __name__ == "__main__":
    unittest.main()
