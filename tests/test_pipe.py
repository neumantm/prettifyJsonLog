import os
import select
import subprocess
import sys
import unittest
from pathlib import Path


@unittest.skipUnless(os.name == "posix", "select on pipes requires POSIX")
class PipeTest(unittest.TestCase):
    def check_output_before_eof(self, line, expected):
        with subprocess.Popen(
            [sys.executable, "-E", "-m", "prettifyJsonLog.prettifyJsonLog"],
            cwd=Path(__file__).resolve().parents[1],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
        ) as process:
            try:
                process.stdin.write(line + b"\n")
                process.stdin.flush()
                # A live log producer can pause indefinitely between entries.
                ready, _, _ = select.select([process.stdout], [], [], 3)
                self.assertTrue(ready, "no output while stdin was still open")
                self.assertEqual(process.stdout.readline(), expected + b"\n")
            finally:
                process.stdin.close()

    def test_formatted_entry(self):
        self.check_output_before_eof(
            b'{"time":"12:34","level":"INFO","msg":"hello"}',
            b"12:34 INFO hello",
        )

    def test_malformed_entry(self):
        self.check_output_before_eof(b"not-json", b"Failed to load line as json: not-json")
