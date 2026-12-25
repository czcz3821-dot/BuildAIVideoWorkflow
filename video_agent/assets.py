"""Optional image-generation provider for illustrated scenes."""
import base64
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


def generate_images(plan, output):
    key = os.environ.get("OPENAI_API_KEY")
    model = os.environ.get("VIDEO_AGENT_IMAGE_MODEL")
    if not key or not model:
        raise ValueError("Set OPENAI_API_KEY and VIDEO_AGENT_IMAGE_MODEL to generate illustrations")
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    paths = []
    for i, scene in enumerate(plan["scenes"], 1):
        req = Request(base + "/images/generations", method="POST",
                      headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
                      data=json.dumps({"model": model, "prompt": scene["visual_prompt"], "n": 1}).encode())
        with urlopen(req, timeout=180) as response:
            image = json.load(response)["data"][0].get("b64_json")
        if not image:
            raise ValueError("Image provider must return base64 image data (b64_json)")
        path = Path(output) / f"visual_{i:02}.png"
        path.write_bytes(base64.b64decode(image, validate=True))
        paths.append(path)
    return paths
