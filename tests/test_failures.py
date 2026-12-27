"""A failed step shows at the end and in the exit code, here and in run-samples.sh.

Stand-ins take the place of the models, the search and Docker: nothing is downloaded or sent.
"""

import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import config  # noqa: E402
import main  # noqa: E402

PLAN = "Step 1: search_web(quantum computing)\nStep 2: summarize_text(search results)"


def found(payload):
    """A search answer as DuckDuckGo sends it."""
    reply = Mock()
    reply.raise_for_status.return_value = None
    reply.json.return_value = payload
    return Mock(return_value=reply)


def run_main(search, summarizer, *options):
    """main.main() with stand-ins; returns (exit code, what it printed)."""
    out = io.StringIO()
    with patch("planner.AutoTokenizer"), patch("planner.AutoModelForSeq2SeqLM"), \
            patch("planner.pipeline", return_value=Mock(return_value=[{"generated_text": PLAN}])), \
            patch("tools.pipeline", return_value=summarizer), patch("tools.requests.get", search), \
            patch.object(config, "RETRY_DELAY_SECONDS", 0), \
            patch.object(sys, "argv", ["main.py", "explain quantum computing to me", *options]), redirect_stdout(out):
        try:
            main.main()
            code = 0
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue()


def summary(text="A short summary"):
    return Mock(return_value=[{"summary_text": text}])


class FailedStepsShow(unittest.TestCase):
    def test_all_steps_work(self):
        code, out = run_main(found({"Abstract": "Qubits."}), summary())
        self.assertEqual(code, 0)
        self.assertIn("AGENTIC PLANNING COMPLETE", out)
        self.assertIn("A short summary", out)

    def test_a_search_that_finds_nothing_is_no_failure(self):
        code, out = run_main(found({}), summary())
        self.assertEqual(code, 0)
        self.assertIn("No detailed results found", out)
        self.assertIn("AGENTIC PLANNING COMPLETE", out)

    def test_a_failed_search(self):
        summarizer = summary()
        code, out = run_main(Mock(side_effect=Exception("no route")), summarizer)
        self.assertEqual(code, 1)
        self.assertNotIn("AGENTIC PLANNING COMPLETE", out)
        self.assertIn("AGENTIC PLANNING FAILED: 2 of 2 steps failed", out)
        self.assertIn("step 1 (search_web): Search failed: no route", out)
        summarizer.assert_not_called()  # the error message is not summarized as if it were a result

    def test_a_search_that_cannot_reach_the_network(self):
        code, out = run_main(Mock(side_effect=requests.ConnectionError("down")), summary())
        self.assertEqual(code, 1)
        self.assertIn("step 1 (search_web): Search failed after 3 attempts", out)

    def test_a_reply_that_is_not_what_the_api_sends(self):
        code, out = run_main(found([]), summary())
        self.assertEqual(code, 1)
        self.assertIn("step 1 (search_web): Search failed: the reply was not what the API sends", out)

    def test_a_crash_inside_a_tool_is_a_failed_step(self):
        code, out = run_main(found({"RelatedTopics": 1}), summary())
        self.assertEqual(code, 1)
        self.assertIn("step 1 (search_web): search_web failed:", out)

    def test_no_steps_asked_for(self):
        code, out = run_main(found({}), summary(), "--max-steps", "0")
        self.assertEqual(code, 1)
        self.assertIn("--max-steps must be at least 1", out)
        self.assertNotIn("AGENTIC PLANNING COMPLETE", out)

    def test_a_failed_summary(self):
        for summarizer in (Mock(side_effect=RuntimeError("out of memory")), Mock(return_value=[]), summary("  ")):
            with self.subTest(summarizer=summarizer):
                code, out = run_main(found({"Abstract": "Qubits."}), summarizer)
                self.assertEqual(code, 1)
                self.assertNotIn("AGENTIC PLANNING COMPLETE", out)
                self.assertIn("AGENTIC PLANNING FAILED: 1 of 2 steps failed", out)
                self.assertIn("step 2 (summarize_text): Summar", out)


class RunSamples(unittest.TestCase):
    def run_samples(self, docker):
        """run-samples.sh with a stand-in command named docker."""
        with tempfile.TemporaryDirectory() as tmp:
            stand_in = Path(tmp) / "docker"
            stand_in.write_text("#!/bin/sh\n" + docker + "\n", encoding="utf-8")
            stand_in.chmod(0o755)
            env = dict(os.environ, PATH=tmp + os.pathsep + os.environ.get("PATH", os.defpath))
            return subprocess.run(["bash", str(ROOT / "run-samples.sh")], input="\n" * 5, env=env,
                                  capture_output=True, text=True, timeout=60)

    def test_every_sample_fails(self):
        done = self.run_samples("exit 1")
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(done.stdout.count("FAILED (exit code 1)"), 5)
        self.assertIn("5 OF 5 SAMPLES FAILED", done.stdout)
        self.assertNotIn("COMPLETED", done.stdout)

    def test_one_sample_fails(self):
        done = self.run_samples('case "$*" in *--explain*) exit 1;; esac')
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(done.stdout.count("✓ COMPLETED"), 4)
        self.assertIn("1 OF 5 SAMPLES FAILED", done.stdout)
        self.assertNotIn("ALL SAMPLES COMPLETED", done.stdout)

    def test_every_sample_works(self):
        done = self.run_samples("exit 0")
        self.assertEqual(done.returncode, 0)
        self.assertEqual(done.stdout.count("✓ COMPLETED"), 5)
        self.assertIn("ALL SAMPLES COMPLETED", done.stdout)


if __name__ == "__main__":
    unittest.main()
