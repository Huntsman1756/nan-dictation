import io
import os
import unittest
import wave
from unittest.mock import patch

import dictation as app


class DictationTests(unittest.TestCase):
    @patch.dict(os.environ, {}, clear=True)
    def test_defaults(self):
        self.assertEqual(app.settings(), ("F8", "es"))
        os.environ.update(DICTATION_HOTKEY="f6", DICTATION_LANGUAGE="EN")
        self.assertEqual(app.settings(), ("F6", "en"))
        os.environ["DICTATION_HOTKEY"] = "F12"
        self.assertEqual(app.settings()[0], "F8")

    def test_audio(self):
        with wave.open(io.BytesIO(app.wav(bytes(32000)))) as wav:
            self.assertEqual(wav.getparams()[:4], (1, 2, 16000, 16000))

    @patch.dict(os.environ, {}, clear=True)
    @patch("dictation.requests.post")
    def test_missing_key(self, post):
        with self.assertRaises(ValueError):
            app.transcribe(b"", "es")
        post.assert_not_called()

    @patch.dict(os.environ, NAN_BUILDERS_API_KEY="test-only")
    @patch("dictation.requests.post")
    def test_upload(self, post):
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"text": " hello "}
        self.assertEqual(app.transcribe(b"sample", "en"), "hello")
        args = post.call_args.kwargs
        self.assertFalse(args["allow_redirects"])
        self.assertEqual(args["data"], {"model": "whisper", "language": "en"})
        self.assertEqual(args["files"]["file"][1], b"sample")
        self.assertEqual(args["headers"]["Authorization"], "Bearer test-only")

    @patch.dict(os.environ, NAN_BUILDERS_API_KEY="test-only")
    @patch("dictation.requests.post")
    def test_redirect_rejected(self, post):
        post.return_value.status_code = 307
        with self.assertRaisesRegex(ValueError, "HTTP 307"):
            app.transcribe(b"sample", "en")
