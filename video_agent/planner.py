"""Generate and validate a structured storyboard."""
import json
import os
from urllib.request import Request, urlopen


def validate(data):
    if not isinstance(data, dict) or not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ValueError("Storyboard must include a nonempty title")
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 12:
        raise ValueError("Storyboard must contain 1–12 scenes")
    for scene in scenes:
        if not isinstance(scene, dict):
            raise ValueError("Each scene must be an object")
        for key in ("narration", "visual_prompt"):
            if not isinstance(scene.get(key), str) or not scene[key].strip():
                raise ValueError(f"Scene is missing {key}")
    return data


def demo_plan(topic):
    return validate({"title": topic, "scenes": [
        {"narration": f"Let's explore {topic}. What makes this subject worth understanding?",
         "visual_prompt": f"Clean opening title card: {topic}"},
        {"narration": f"Start with the basics of {topic}, and consider how the concept applies in everyday life.",
         "visual_prompt": f"Simple illustrative overview of {topic}"},
        {"narration": f"The next step is to ask questions, compare examples, and keep learning about {topic}.",
         "visual_prompt": f"Closing title card with a takeaway about {topic}"},
    ]})


def ai_plan(topic):
    key = os.environ.get("OPENAI_API_KEY")
    model = os.environ.get("VIDEO_AGENT_MODEL")
    if not key or not model:
        raise ValueError("Set OPENAI_API_KEY and VIDEO_AGENT_MODEL, or use --demo")
    prompt = (
        "Create a short educational video storyboard. Return JSON only with "
        "a title and 3–6 scenes. Each scene has narration (1–2 concise sentences) "
        "and visual_prompt (specific original visual description). Avoid invented facts. "
        "Use the topic's language. Topic: " + topic
    )
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    req = Request(base + "/chat/completions", method="POST",
                  headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
                  data=json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}],
                                   "response_format": {"type": "json_object"}}).encode())
    with urlopen(req, timeout=90) as response:
        result = json.load(response)
    return validate(json.loads(result["choices"][0]["message"]["content"]))
