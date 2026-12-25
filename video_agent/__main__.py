"""Command-line entry point."""
import argparse
import json
import sys
from pathlib import Path
from urllib.error import URLError
from subprocess import CalledProcessError
from .planner import ai_plan, demo_plan
from .assets import generate_images
from .render import render, captions


def main(argv=None):
    parser = argparse.ArgumentParser(description="Turn a topic into a video storyboard and preview.")
    parser.add_argument("topic")
    parser.add_argument("--demo", action="store_true", help="Use deterministic planning without a network or API key")
    parser.add_argument("--images", action="store_true", help="Generate original scene illustrations using configured image provider (may incur fees)")
    parser.add_argument("--render", action="store_true", help="Render a local narrated MP4 preview")
    parser.add_argument("--output", type=Path, default=Path("output"))
    parser.add_argument("--voice", default="Samantha", help="macOS say voice")
    args = parser.parse_args(argv)
    try:
        if not args.topic.strip():
            raise ValueError("Topic cannot be empty")
        plan = demo_plan(args.topic) if args.demo else ai_plan(args.topic)
        args.output.mkdir(parents=True, exist_ok=True)
        storyboard = args.output / "storyboard.json"
        storyboard.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        # Planning-only captions use estimated timings; rendering replaces them.
        lengths = [max(3.0, len(s["narration"].split()) / 2.5) for s in plan["scenes"]]
        (args.output / "captions.srt").write_text(captions(plan["scenes"], lengths), encoding="utf-8")
        print(storyboard)
        images = generate_images(plan, args.output) if args.images else None
        if args.render:
            print(render(plan, args.output, args.voice, images))
    except (ValueError, KeyError, URLError, OSError, RuntimeError, CalledProcessError) as exc:
        print(f"Workflow failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
