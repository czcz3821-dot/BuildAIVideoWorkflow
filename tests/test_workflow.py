import json
import tempfile
import unittest
from pathlib import Path
from video_agent.__main__ import main
from video_agent.planner import demo_plan, validate
from video_agent.render import captions, srt_time


class WorkflowTests(unittest.TestCase):
    def test_demo(self):
        plan = demo_plan("How batteries work")
        self.assertEqual(plan["title"], "How batteries work")
        self.assertEqual(len(plan["scenes"]), 3)

    def test_invalid_plan(self):
        with self.assertRaises(ValueError):
            validate({"title": "Test", "scenes": [{"narration": "Hello"}]})

    def test_timestamp(self):
        self.assertEqual(srt_time(3661.125), "01:01:01,125")

    def test_captions(self):
        result = captions([{"narration": "One"}, {"narration": "Two"}], [2.5, 3])
        self.assertIn("00:00:02,500 --> 00:00:05,500", result)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            self.assertEqual(main(["Test topic", "--demo", "--output", folder]), 0)
            self.assertEqual(json.loads((output / "storyboard.json").read_text())["title"], "Test topic")
            self.assertTrue((output / "captions.srt").exists())


if __name__ == "__main__":
    unittest.main()
