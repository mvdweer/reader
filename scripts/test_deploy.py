"""Check that an incorrect destination or damaged upload cannot replace the site."""
import os
import ssl
import unittest
from unittest.mock import patch

import deploy


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(os.environ, {
            "ANTAGONIST_FTP_HOST": "s123.webhostingserver.nl",
            "ANTAGONIST_FTP_DIR": "./public_html/",
            "ANTAGONIST_FTP_USER": "test-account",
            "ANTAGONIST_FTP_PASSWORD": "test-value",
        }, clear=True)
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.files = {}
        self.tls = patch("deploy.ftplib.FTP_TLS")
        self.factory = self.tls.start()
        self.addCleanup(self.tls.stop)
        self.ftp = self.factory.return_value.__enter__.return_value
        self.ftp.storbinary.side_effect = lambda cmd, stream: self.files.__setitem__(cmd[5:], stream.read())
        self.ftp.retrbinary.side_effect = lambda cmd, write: write(self.files[cmd[5:]])
        self.content = (deploy.ROOT / "index.html").read_bytes()

    def test_missing_settings_stop_before_connecting(self):
        del os.environ["ANTAGONIST_FTP_DIR"]
        with self.assertRaisesRegex(ValueError, "ANTAGONIST_FTP_DIR"):
            deploy.publish()
        self.factory.assert_not_called()

    def test_wrong_document_root_leaves_homepage_untouched(self):
        with patch("deploy.fetch", return_value=b"wrong directory"):
            with self.assertRaisesRegex(ValueError, "document root"):
                deploy.publish()
        self.ftp.rename.assert_not_called()
        self.assertEqual(len(self.files), 1)
        self.assertTrue(next(iter(self.files)).startswith("reader-target-check-"))
        self.ftp.delete.assert_called_once()

    def test_corrupt_upload_leaves_homepage_untouched(self):
        self.ftp.retrbinary.side_effect = lambda cmd, write: write(b"incomplete")
        with patch("deploy.fetch", side_effect=lambda name: self.files[name]):
            with self.assertRaisesRegex(ValueError, "readback"):
                deploy.publish()
        self.ftp.rename.assert_not_called()

    def test_only_verified_homepage_is_published_over_tls(self):
        with patch("deploy.fetch", side_effect=lambda name: self.files[name]), patch("deploy.verify_live") as live:
            deploy.publish()
        context = self.factory.call_args.kwargs["context"]
        self.assertTrue(context.check_hostname)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.ftp.prot_p.assert_called_once()
        self.ftp.connect.assert_called_once_with("s123.webhostingserver.nl", 21)
        self.ftp.cwd.assert_called_once_with("./public_html/")
        stage, target = self.ftp.rename.call_args.args
        self.assertEqual(target, "index.html")
        self.assertEqual(self.files[stage], self.content)
        self.assertEqual(len(self.files), 2)
        live.assert_called_once()
        self.assertEqual(live.call_args.args[0], self.content)

    def test_different_live_page_is_not_reported_as_success(self):
        with patch("deploy.fetch", return_value=b"another homepage"), patch("deploy.time.sleep"):
            with self.assertRaisesRegex(RuntimeError, "does not match"):
                deploy.verify_live(self.content, "test")


if __name__ == "__main__":
    unittest.main()
