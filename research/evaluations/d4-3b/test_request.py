import tempfile
import unittest
from pathlib import Path
from request import prepare_request, TRACKS


class RequestTests(unittest.TestCase):
    def test_tracks_and_extra_file(self):
        for track, names in TRACKS.items():
            with self.subTest(track=track), tempfile.TemporaryDirectory() as root:
                bundle = Path(root)
                for name in names:
                    (bundle / name).write_text(name, encoding="utf-8")
                result = prepare_request(bundle, track)
                self.assertEqual(result, prepare_request(bundle, track))
                self.assertEqual(set(result["file_sha256"]), set(names))
                self.assertEqual(result["live_gate"], "BLOCKED")
                (bundle / "oracle.py").write_text("secret")
                with self.assertRaises(ValueError):
                    prepare_request(bundle, track)

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):
                prepare_request(Path(root), "interpretation")
