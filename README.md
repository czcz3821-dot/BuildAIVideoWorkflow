# BuildAIVideoWorkflow

A lightweight prompt-to-video agent prototype. Enter a topic, generate a
structured narration and storyboard, create timed subtitles, and optionally
assemble a narrated MP4 preview locally.

## Quick start

Requires Python 3.9+. The planning-only demo uses the standard library.

```bash
python3 -m video_agent "How solar panels work" --demo
```

This creates `output/storyboard.json` and `output/captions.srt` with estimated
timings. The deterministic demo uses generic narration templates, not an LLM.

For model-generated planning, configure an OpenAI-compatible chat-completions
endpoint and a model that supports JSON responses.

```bash
export OPENAI_API_KEY="your-key"
export VIDEO_AGENT_MODEL="your-model"
python3 -m video_agent "How solar panels work"
```

Optional: set `OPENAI_BASE_URL` for your chosen compatible endpoint.
Never commit your API key.

## Generate a local video preview (macOS)

Install FFmpeg separately (for example, via Homebrew).
The renderer uses macOS `say` for narration and FFmpeg for editing.

```bash
python3 -m video_agent "How solar panels work" --demo --render
```

The default MP4 contains colored scene placeholders, narration and a selectable subtitle
track. Optionally generate scene illustrations with an image provider returning base64 data:

```bash
export VIDEO_AGENT_IMAGE_MODEL="your-image-model"
python3 -m video_agent "How solar panels work" --images --render
```

This uses the configured API key and endpoint and may incur provider charges. The
prototype assembles still illustrations rather than AI-generated motion footage.
Use `--voice` to select an installed macOS voice, and `--output` for a different
output directory. Existing artifacts at the selected output path are overwritten.

## Architecture

Topic → storyboard planner → validated scene JSON → narration and preview clips
→ captions → final MP4.

- `planner.py`: deterministic demo or AI-powered structured planning.
- `assets.py`: optional still-image generation.
- `render.py`: narration, scene assembly and subtitle export.
- `__main__.py`: CLI orchestration.
- `tests/`: unit and CLI tests.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Roadmap

- Additional image and motion-video generation provider adapters.
- Cross-platform speech synthesis.
- Asynchronous jobs, retries and per-scene caching.
- Browser-based storyboard editor and video preview.
- Automated media rendering integration tests.
