"""Local fallback renderer: gradient story cards, macOS TTS and FFmpeg."""
import math
import shutil
import subprocess
from pathlib import Path


def run(*args):
    subprocess.run([str(a) for a in args], check=True, stdout=subprocess.DEVNULL)


def duration(path):
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True).strip())


def srt_time(seconds):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def captions(scenes, lengths):
    offset = 0.0
    blocks = []
    for i, (scene, length) in enumerate(zip(scenes, lengths), 1):
        end = offset + length
        blocks.append(f"{i}\n{srt_time(offset)} --> {srt_time(end)}\n{scene['narration']}\n")
        offset = end
    return "\n".join(blocks)


def render(plan, output, voice="Samantha", images=None):
    output = Path(output).resolve()
    if any(not shutil.which(tool) for tool in ("ffmpeg", "ffprobe", "say")):
        raise RuntimeError("Video rendering requires FFmpeg (ffmpeg/ffprobe) and macOS say")
    if images is not None and len(images) != len(plan["scenes"]):
        raise ValueError("One illustration is required per scene")
    clips, lengths = [], []
    for i, scene in enumerate(plan["scenes"], 1):
        audio = output / f"scene_{i:02}.aiff"
        clip = output / f"scene_{i:02}.mp4"
        # Argument list prevents command injection from generated narration.
        narration = scene["narration"]
        audio_text = output / f"scene_{i:02}.txt"
        audio_text.write_text(narration, encoding="utf-8")
        run("say", "-v", voice, "-f", audio_text, "-o", audio)
        length = math.ceil(max(duration(audio), 1) * 30) / 30
        lengths.append(length)
        # A different color per scene makes the offline fallback visually distinct.
        color = ("0x14213D", "0x244D61", "0x4A365F")[((i-1) % 3)]
        if images:
            source = ["-loop", "1", "-framerate", "30", "-i", images[i-1]]
            video_filter = ["-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2"]
        else:
            source = ["-f", "lavfi", "-i", f"color=c={color}:s=1280x720:r=30"]
            video_filter = []
        run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            *source, "-i", audio, *video_filter, "-af", "apad", "-t", f"{length:.6f}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", clip)
        clips.append(clip)
    # Relative fixed basenames avoid concat escaping and arbitrary file references.
    manifest = output / "concat.txt"
    manifest.write_text("".join(f"file '{clip.name}'\n" for clip in clips), encoding="utf-8")
    subtitles = output / "captions.srt"
    subtitles.write_text(captions(plan["scenes"], lengths), encoding="utf-8")
    final = output / "video.mp4"
    run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "concat", "-safe", "1", "-i", manifest,
        "-i", subtitles, "-map", "0:v", "-map", "0:a", "-map", "1:s",
        "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text",
        "-metadata:s:s:0", "language=und", "-movflags", "+faststart", final)
    return final
