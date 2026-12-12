"""Turn a project script into a narrated, captioned video.

Usage:
    uv run make_video.py projects/<game>/<name>/script.json [--images fal|magichour] [--force]

Projects are grouped by game (projects/coc, projects/wuwa, projects/mlbb) so each game's
videos, art and settings stay separate.

For each scene the pipeline generates narration (ElevenLabs, with word
timings) and a clip: either an AI image (fal.ai FLUX or Magic Hour) turned
into a Ken Burns clip, or, with "visuals": "motion" in the script, a canvas
animation from the project's motion.html rendered by motion/render.js. It then
crossfades the clips, lays the narration underneath and burns in captions.
Generated assets are cached in output/<game>/<name>/ so re-runs only redo what
changed; pass --force to regenerate everything.
"""

import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

FPS = 30
SCENE_PAD = 0.45  # seconds of silence after each scene's narration
XFADE = 0.5  # crossfade length between scenes
TTS_MODEL = "eleven_multilingual_v2"
IMAGE_MODEL = "fal-ai/flux/dev"
# Magic Hour free accounts are limited to 640px output; paid tiers can raise these.
MH_MODEL = os.environ.get("MAGIC_HOUR_MODEL", "qwen-image-2.1")
MH_RESOLUTION = os.environ.get("MAGIC_HOUR_RESOLUTION", "640px")
TTS_SLOTS = threading.Semaphore(2)  # ElevenLabs plans cap concurrent requests


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def probe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        check=True, capture_output=True, text=True,
    ).stdout
    return float(out.strip())


def fingerprint(*parts):
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:16]


def is_fresh(path, key):
    """True if `path` exists and was built from inputs hashing to `key`."""
    stamp = path.with_suffix(path.suffix + ".key")
    return path.exists() and stamp.exists() and stamp.read_text() == key


def mark(path, key):
    path.with_suffix(path.suffix + ".key").write_text(key)


# --- narration -------------------------------------------------------------

# Channel owner's rule: spend the free keys first; a premium key is used only for what the free ones can't do (a
# voice-library voice such as Hana's host voice) or once they run out of credit.
ELEVEN_FREE_KEY_VARS = ("ELEVENLABS_API_KEY_8", "ELEVENLABS_API_KEY_5", "ELEVENLABS_API_KEY_6", "ELEVENLABS_API_KEY_7")
ELEVEN_PREMIUM_KEY_VARS = ("ELEVENLABS_API_KEY", "ELEVENLABS_API_KEY_2", "ELEVENLABS_API_KEY_3", "ELEVENLABS_API_KEY_4")
ELEVEN_KEY_VARS = ELEVEN_FREE_KEY_VARS + ELEVEN_PREMIUM_KEY_VARS
_spent_keys = set()          # key variables that have run out of credit this run
_spent_lock = threading.Lock()


def _out_of_credit(r):
    if r.status_code not in (401, 402):
        return False
    try:
        detail = r.json().get("detail", {})
    except ValueError:
        return False
    return isinstance(detail, dict) and detail.get("code") in ("quota_exceeded", "insufficient_credits")


def eleven_post(url, body, timeout):
    """POST to ElevenLabs with the first key that can do it: the free keys first, then the premium ones (on quota errors
    or when a free key may not use a voice-library voice)."""
    keys = [v for v in ELEVEN_KEY_VARS if os.environ.get(v)]
    last = None
    for var in keys:
        with _spent_lock:
            if var in _spent_keys:
                continue
        for attempt in range(5):
            with TTS_SLOTS:
                r = requests.post(url, headers={"xi-api-key": os.environ[var]}, json=body, timeout=timeout)
            if r.status_code != 429:
                break
            time.sleep(2 ** attempt)
        if r.status_code == 402 and "paid_plan_required" in r.text:
            last = r  # a free key can't use voice-library voices: try the next key, but keep this one for the rest
            continue
        if _out_of_credit(r):
            with _spent_lock:
                if var not in _spent_keys:
                    _spent_keys.add(var)
                    print(f"  {var} is out of credit, switching to the next key")
            last = r
            continue
        return r
    if last is None:
        raise RuntimeError("No ElevenLabs key with credit left (set ELEVENLABS_API_KEY or _2 to _7 in .env)")
    return last


def synthesize(scene_idx, scenes, voice_id, out_dir, force):
    text = scenes[scene_idx]["narration"]
    audio = out_dir / f"scene{scene_idx:02d}.mp3"
    timing = out_dir / f"scene{scene_idx:02d}.timing.json"
    key = fingerprint(text, voice_id, TTS_MODEL)
    if not force and is_fresh(audio, key) and timing.exists():
        return
    body = {
        "text": text,
        "model_id": TTS_MODEL,
        "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35},
    }
    # Neighbouring text keeps intonation consistent across separately generated scenes.
    if scene_idx > 0:
        body["previous_text"] = scenes[scene_idx - 1]["narration"]
    if scene_idx + 1 < len(scenes):
        body["next_text"] = scenes[scene_idx + 1]["narration"]
    r = eleven_post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps", body, 120)
    r.raise_for_status()
    data = r.json()
    audio.write_bytes(base64.b64decode(data["audio_base64"]))
    timing.write_text(json.dumps(data["alignment"]))
    mark(audio, key)
    print(f"  narration {scene_idx + 1}/{len(scenes)} done")


LINE_GAP = 0.28          # silence between dialogue lines (s)
_KOKORO = None
_KOKORO_LOCK = threading.Lock()


def kokoro_line(text, voice, speed=1.0):
    """Synthesize one line locally with Kokoro; returns (float32 samples @ 24 kHz)."""
    global _KOKORO
    from kokoro_onnx import Kokoro  # optional dependency: uv run --extra local-audio
    with _KOKORO_LOCK:
        if _KOKORO is None:
            m = Path(__file__).parent / "models" / "kokoro"
            _KOKORO = Kokoro(str(m / "kokoro-v1.0.onnx"), str(m / "voices-v1.0.bin"))
        audio, sr = _KOKORO.create(text, voice=voice, speed=speed, lang="en-gb" if voice.startswith("b") else "en-us")
    return audio, sr


def eleven_line(text, voice_id, out_wav):
    """Synthesize one line with ElevenLabs; returns (float32 samples @ 24 kHz)."""
    import numpy as np
    body = {"text": text, "model_id": TTS_MODEL, "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35}}
    r = eleven_post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}", body, 120)
    r.raise_for_status()
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", "24000", "pipe:1"],
                         input=r.content, capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype="<f4").copy(), 24000


# Expressive character voices (long episodes): Chatterbox, run in its own environment by tools/emotive_tts.py.
EMOTIVE_PY = Path(os.environ.get("EMOTIVE_PYTHON", Path.home() / ".venvs" / "chatterbox" / "bin" / "python"))
EMOTIVE_REF_TEXT = ("I have walked a long road to get here, through rain and wind and fire. "
                    "Some days were bright, some days were hard, and I would do it all again tomorrow.")


def emotion_for(line):
    """Chatterbox (exaggeration, cfg_weight) for a cast line: shouts get the most, questions a little more."""
    text = line[1]
    if len(line) > 2 and isinstance(line[2], dict) and "emo" in line[2]:
        return float(line[2]["emo"]), float(line[2].get("cfg", 0.4))
    words = re.findall(r"[A-Za-z']+", text)
    if "!" in text or any(len(w) > 1 and w.isupper() for w in words):
        return 0.85, 0.3
    if "?" in text:
        return 0.6, 0.45
    return 0.55, 0.5


def emotive_skip(spec):
    return set(spec["emotive"].get("skip", ["narrator"])) if spec.get("emotive") else None


# Words the local voices get wrong, respelled for them (the on-screen text keeps the real spelling).
SAY_AS = {"elixir": "elixer"}


def speech_text(text):
    """The text a local voice reads. Words in capitals are emphasis in our scripts, but the voices spell
    them out ("ONE" -> "O. N. E."), so they are spoken in normal case; emotion_for still sees the capitals."""
    def fix(m):
        w = m.group(0)
        if len(w) > 1 and w.isupper():
            w = w.lower()
        low = w.lower()
        if low in SAY_AS:
            w = SAY_AS[low] if w.islower() else SAY_AS[low].capitalize()
        return w
    text = re.sub(r"[A-Za-z]+", fix, text)
    # Capitalise the start of each sentence again after lower-casing.
    return re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), text)


def is_silent(text):
    """A line like "..." is a held beat: a pause, with its bubble on screen, rather than a voice."""
    return not re.search(r"[A-Za-z0-9]", text)


def emotive_engine(spec):
    return spec["emotive"].get("engine", "chatterbox")


def emotive_voice(spec, who):
    """The voice a character line is acted in: the emotive cast if the script gives one, else the main cast."""
    return spec["emotive"].get("cast", spec["cast"])[who]


def v3_text(line):
    """ElevenLabs v3 reads acting directions in square brackets: L("king", "MINE!", "shouting") -> "[shouting] MINE!".
    Capitals stay as they are: v3 treats them as emphasis rather than spelling them out."""
    tone = line[2].get("tone") if len(line) > 2 and isinstance(line[2], dict) else None
    return f"[{tone}] {line[1]}" if tone else line[1]


def emotive_path(out_dir, voice, line, engine="chatterbox"):
    if engine == "eleven_v3":
        h = hashlib.sha1(json.dumps(["eleven_v3", voice, v3_text(line)]).encode()).hexdigest()[:16]
    else:
        ex, cfg = emotion_for(line)
        h = hashlib.sha1(json.dumps([voice, speech_text(line[1]), ex, cfg]).encode()).hexdigest()[:16]
    return out_dir / "lines" / f"{h}.wav"


def eleven_v3_line(text, voice_id):
    """One acted line from ElevenLabs v3 (stability 0.5, "Natural"); returns (float32 samples, 24 kHz)."""
    import numpy as np
    body = {"text": text, "model_id": "eleven_v3", "voice_settings": {"stability": 0.5}}
    r = eleven_post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}", body, 180)
    r.raise_for_status()
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", "24000", "pipe:1"],
                         input=r.content, capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype="<f4").copy(), 24000


def prepare_emotive_v3(spec, out_dir, skip):
    """Act every character line with ElevenLabs v3, each cached as lines/<hash>.wav."""
    import soundfile as sf
    jobs = {}
    for sc in spec["scenes"]:
        for line in sc.get("lines", []):
            if line[0] in skip or is_silent(line[1]):
                continue
            voice = emotive_voice(spec, line[0])
            out = emotive_path(out_dir, voice, line, "eleven_v3")
            if not out.exists():
                jobs[str(out)] = (v3_text(line), voice, line[0])
    if not jobs:
        return
    # Voice the main characters first, so a key running dry costs the minor roles, not the leads.
    first = spec["emotive"].get("priority", [])
    jobs = dict(sorted(jobs.items(), key=lambda kv: first.index(kv[1][2]) if kv[1][2] in first else len(first)))
    print(f"Acting {len(jobs)} character lines with ElevenLabs v3 ({sum(len(j[0]) for j in jobs.values())} characters)...")

    def one(item):
        out, (text, voice, _) = item
        a, sr = eleven_v3_line(text, voice)
        sf.write(out + ".tmp.wav", a, sr)
        os.replace(out + ".tmp.wav", out)

    failed = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for item, fut in [(it, pool.submit(one, it)) for it in jobs.items()]:
            try:
                fut.result()
            except Exception as e:  # out of credit, network: keep what was made, report the rest
                failed.append((item[1][0], str(e)[:120]))
    if failed and spec["emotive"].get("fallback"):
        print(f"  ElevenLabs v3 could not voice {len(failed)} of {len(jobs)} lines (first: {failed[0]}); "
              "they use the local placeholder voice until run again with credit.")
    elif failed:
        sys.exit(f"ElevenLabs v3 could not voice {len(failed)} of {len(jobs)} lines (first: {failed[0]}). "
                 "Lines already made are cached; run again once the key has credit.")


def prepare_emotive(spec, out_dir):
    """Voice every character line (not the narrator) in one batch, before the scenes are assembled.

    Engine "eleven_v3": ElevenLabs v3 acts each line from its tone tag, in the emotive cast's voices.
    Engine "chatterbox" (default): Chatterbox, with each character's Kokoro voice as the reference.
    """
    skip = emotive_skip(spec)
    if skip is None:
        return
    (out_dir / "lines").mkdir(exist_ok=True)
    if emotive_engine(spec) == "eleven_v3":
        return prepare_emotive_v3(spec, out_dir, skip)
    import soundfile as sf
    if not EMOTIVE_PY.exists():
        sys.exit(f"Expressive voices need Chatterbox: see the setup in tools/emotive_tts.py ({EMOTIVE_PY} missing).")
    refs = out_dir / "refs"
    refs.mkdir(exist_ok=True)
    jobs = {}
    for sc in spec["scenes"]:
        for line in sc.get("lines", []):
            if line[0] in skip:
                continue
            voice = spec["cast"][line[0]]
            out = emotive_path(out_dir, voice, line)
            if out.exists() or str(out) in jobs:
                continue
            ref = refs / f"{voice}.wav"
            if not ref.exists():
                a, sr = kokoro_line(EMOTIVE_REF_TEXT, voice, 1.0)
                sf.write(ref, a, sr)
            ex, cfg = emotion_for(line)
            jobs[str(out)] = {"text": speech_text(line[1]), "ref": str(ref), "exaggeration": ex, "cfg": cfg, "out": str(out)}
    if not jobs:
        return
    print(f"Voicing {len(jobs)} character lines with emotion (Chatterbox, slow on CPU)...")
    jf = out_dir / "emotive_jobs.json"
    jf.write_text(json.dumps(list(jobs.values()), indent=1))
    with open(out_dir / "emotive.log", "w") as log:
        r = subprocess.run([str(EMOTIVE_PY), str(Path(__file__).parent / "tools" / "emotive_tts.py"), str(jf)], stderr=log)
    if r.returncode:
        sys.exit(f"Chatterbox failed; see {out_dir / 'emotive.log'}")


def recorded_clip(spec, line):
    """The recorded audio for a line, if the script uses recorded clips ("clips_dir") and this one exists.

    Lines carry their clip number in line[2]["clip"]; the file is <clips_dir>/clip-NNN.<mp3|wav|m4a|ogg>."""
    folder = spec.get("clips_dir")
    num = line[2].get("clip") if len(line) > 2 and isinstance(line[2], dict) else None
    if not folder or num is None:
        return None
    for ext in ("mp3", "wav", "m4a", "ogg", "webm"):
        p = Path(folder) / f"clip-{num:03d}.{ext}"
        if p.exists():
            return p
    return None


def decode_audio(path):
    """Any audio file -> (float32 mono samples at 24 kHz, 24000)."""
    import numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "24000", "pipe:1"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype="<f4").copy(), 24000


def synthesize_lines(scene_idx, scene, spec, out_dir, force):
    """Voice a scene written as cast lines: [[speaker, text], ...].

    Each line is synthesized on its own (Kokoro locally, or ElevenLabs when spec["tts"] == "elevenlabs"),
    joined with short pauses, and timed per character within its line, so the rest of the pipeline sees the
    same alignment format as ElevenLabs' with-timestamps output. Line boundaries go to sceneNN.lines.json.
    """
    import numpy as np
    import soundfile as sf
    provider, cast, speed = spec.get("tts", "kokoro"), spec["cast"], spec.get("speed", 1.0)
    audio = out_dir / f"scene{scene_idx:02d}.mp3"
    timing = out_dir / f"scene{scene_idx:02d}.timing.json"
    lines_path = out_dir / f"scene{scene_idx:02d}.lines.json"
    skip = emotive_skip(spec)
    clips = [recorded_clip(spec, line) for line in scene["lines"]]
    key = fingerprint(scene["lines"], {k: cast[k] for k in {l[0] for l in scene["lines"]}}, provider, speed, TTS_MODEL, spec.get("emotive"),
                      [(c.name, c.stat().st_size, c.stat().st_mtime_ns) if c else None for c in clips],
                      [skip is not None and l[0] not in skip and not is_silent(l[1])
                       and emotive_path(out_dir, emotive_voice(spec, l[0]), l, emotive_engine(spec)).exists() for l in scene["lines"]])
    if not force and is_fresh(audio, key) and timing.exists() and lines_path.exists():
        return
    chunks, chars, starts, ends, meta, t = [], [], [], [], [], 0.0
    sr = 24000
    for n, line in enumerate(scene["lines"]):
        who, text = line[0], line[1]
        if is_silent(text):
            a = np.zeros(int(1.2 * sr), dtype="float32")
        elif clips[n]:
            a, sr = decode_audio(clips[n])
        elif provider == "elevenlabs":
            a, sr = eleven_line(text, cast[who], out_dir)
        elif skip is not None and who not in skip and (emo := emotive_path(out_dir, emotive_voice(spec, who), line, emotive_engine(spec))).exists():
            a, sr = sf.read(emo, dtype="float32")
        else:
            a, sr = kokoro_line(speech_text(text), cast[who], speed)
        if (skip is not None or spec.get("clips_dir")) and len(a) and not is_silent(text):
            # Even out the two engines: every line to the same speech level, peaks kept under full scale.
            rms = float(np.sqrt(np.mean(a ** 2))) or 1.0
            a = a * min(0.085 / rms, 0.97 / (float(np.abs(a).max()) or 1.0))
        # Trim Kokoro's leading/trailing near-silence so timings sit on the speech.
        loud = np.where(np.abs(a) > 0.01)[0]
        if len(loud) and not is_silent(text):
            a = a[max(0, loud[0] - int(0.03 * sr)): loud[-1] + int(0.06 * sr)]
        dur = len(a) / sr
        body = (" " if n else "") + text
        # Spread characters across the line, weighting letters over spaces/punctuation a little.
        weights = [1.0 if ch.isalnum() else 0.5 for ch in body]
        total = sum(weights) or 1
        acc = t - (dur / total * weights[0] if n else 0)
        for ch, wgt in zip(body, weights):
            step = dur * wgt / total
            chars.append(ch); starts.append(round(max(acc, t), 3)); ends.append(round(max(acc + step, t), 3)); acc += step
        meta.append([who, text, round(t, 3), round(t + dur, 3)])
        chunks.append(a)
        t += dur
        if n < len(scene["lines"]) - 1:
            chunks.append(np.zeros(int(LINE_GAP * sr), dtype="float32")); t += LINE_GAP
    wav = out_dir / f"scene{scene_idx:02d}.wav"
    sf.write(wav, np.concatenate(chunks), sr)
    run(["ffmpeg", "-y", "-i", str(wav), "-c:a", "libmp3lame", "-q:a", "2", str(audio)])
    wav.unlink()
    timing.write_text(json.dumps({"characters": chars, "character_start_times_seconds": starts, "character_end_times_seconds": ends}))
    lines_path.write_text(json.dumps(meta))
    mark(audio, key)
    print(f"  dialogue {scene_idx + 1} done ({len(scene['lines'])} lines, {t:.1f}s)")


def words_from_alignment(alignment):
    """Collapse per-character timings into (word, start, end) tuples."""
    words, current, start, end = [], "", None, None
    for ch, s, e in zip(alignment["characters"],
                        alignment["character_start_times_seconds"],
                        alignment["character_end_times_seconds"]):
        if ch.isspace():
            if current:
                words.append((current, start, end))
            current, start = "", None
            continue
        if start is None:
            start = s
        current += ch
        end = e
    if current:
        words.append((current, start, end))
    return words


# --- images ----------------------------------------------------------------

def generate_image(provider, scene_idx, prompt, width, height, out_dir, force):
    path = out_dir / f"scene{scene_idx:02d}.png"
    model = {"fal": IMAGE_MODEL, "pollinations": POLLINATIONS_MODEL}.get(provider, (MH_MODEL, MH_RESOLUTION))
    if provider == "local":  # drawn beforehand on this machine (tools/flux_local.py); nothing to fetch
        if not path.exists():
            raise SystemExit(f"{path.name} is missing: draw the scenes first with tools/flux_local.py")
        return
    key = fingerprint(prompt, width, height, provider, model)
    if not force and is_fresh(path, key):
        return
    if provider == "magichour":
        magic_hour_image(scene_idx, prompt, width, height, out_dir.name, path)
    elif provider == "pollinations":
        pollinations_image(scene_idx, prompt, width, height, path)
    else:
        fal_image(scene_idx, prompt, width, height, path)
    mark(path, key)
    print(f"  image {scene_idx + 1} done")


UPSCALE_MODEL = Path(os.environ.get("UPSCALE_MODEL", Path.home() / "models" / "RealESRGAN_x4plus_anime_6B.pth"))
# The upscaler runs in the image environment (torch + spandrel); see tools/upscale.py.
UPSCALE_PY = Path(os.environ.get("UPSCALE_PYTHON", Path.home() / ".venvs" / "imagegen" / "bin" / "python"))


def upscale_images(paths, width):
    """Upscale every image narrower than the video 4x with tools/upscale.py (Real-ESRGAN anime, in EMOTIVE_PY's env)."""
    def image_width(p):
        return int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width", "-of", "csv=p=0", str(p)],
                                  capture_output=True, text=True, check=True).stdout.split()[0])
    small = [str(p) for p in paths if image_width(p) < width]
    if not small:
        return
    if not (UPSCALE_PY.exists() and UPSCALE_MODEL.exists()):
        sys.exit(f"Upscaling needs {UPSCALE_PY} and {UPSCALE_MODEL}: see the setup in tools/upscale.py.")
    print(f"Upscaling {len(small)} images...")
    subprocess.run([str(UPSCALE_PY), str(Path(__file__).parent / "tools" / "upscale.py"), str(UPSCALE_MODEL), *small], check=True)


POLLINATIONS_MODEL = os.environ.get("POLLINATIONS_MODEL", "black-forest-labs/flux.2-klein-4b")


def pollinations_image(scene_idx, prompt, width, height, path):
    """One image from Pollinations (gen.pollinations.ai) with POLLINATIONS_API_KEY; retried on rate limits."""
    from urllib.parse import quote
    url = f"https://gen.pollinations.ai/image/{quote(prompt)}"
    params = {"model": POLLINATIONS_MODEL, "width": width, "height": height, "seed": 1000 + scene_idx, "nologo": "true"}
    for attempt in range(6):
        r = requests.get(url, params=params, headers={"Authorization": f"Bearer {os.environ['POLLINATIONS_API_KEY']}"}, timeout=300)
        if r.status_code not in (429, 500, 502, 503, 504):
            break
        time.sleep(5 * 2 ** attempt)
    r.raise_for_status()
    if not r.headers.get("content-type", "").startswith("image/"):
        raise RuntimeError(f"Pollinations image {scene_idx + 1}: unexpected response {r.text[:200]}")
    # Pollinations returns JPEG; the pipeline expects sceneNN.png.
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "pipe:0", str(path)], input=r.content, check=True)


def magic_hour_image(scene_idx, prompt, width, height, project, path):
    from magic_hour import Client

    client = Client(token=os.environ["MAGIC_HOUR_API_KEY"])
    aspect = "9:16" if height > width else "16:9" if width > height else "1:1"
    with tempfile.TemporaryDirectory() as tmp:
        result = client.v1.ai_image_generator.generate(
            image_count=1, aspect_ratio=aspect, model=MH_MODEL, resolution=MH_RESOLUTION,
            style={"prompt": prompt}, name=f"{project}-scene{scene_idx:02d}",
            download_directory=tmp,
        )
        if result.status != "complete" or not result.downloaded_paths:
            raise RuntimeError(f"Magic Hour image {scene_idx + 1} failed: {result.status} {result.error}")
        shutil.move(result.downloaded_paths[0], path)


def fal_image(scene_idx, prompt, width, height, path):
    r = requests.post(
        f"https://fal.run/{IMAGE_MODEL}",
        headers={"Authorization": f"Key {os.environ['FAL_KEY']}"},
        json={
            "prompt": prompt,
            # FLUX wants dimensions divisible by 16; we crop to the exact size later.
            "image_size": {"width": -(-width // 16) * 16, "height": -(-height // 16) * 16},
            "num_inference_steps": 28,
            "guidance_scale": 3.5,
            "seed": 1000 + scene_idx,
            "enable_safety_checker": True,
            "output_format": "png",
        },
        timeout=300,
    )
    r.raise_for_status()
    url = r.json()["images"][0]["url"]
    img = requests.get(url, timeout=120)
    img.raise_for_status()
    path.write_bytes(img.content)


# --- video -----------------------------------------------------------------

# Motion effects layered over each Ken Burns clip. A scene picks them with "fx" in its script.
FX_DEFAULT = ["snow"]


def particles(label, w, h, seconds, cell, density, blur, fall, drift, tint=(1, 1, 1), strength=1.0):
    """A layer of soft dots that scrolls across the frame (snow falling, embers rising).

    A random still texture is drawn once at low resolution, thresholded into sparse dots,
    scaled up and blurred into soft flakes, then scrolled with wrap-around every frame.
    """
    lw, lh = w // cell, h // cell
    # ffmpeg's uniform noise on mid-gray spans roughly 76-175, about 1% of pixels per value.
    cut = 175 - max(1, round(100 * density))
    peak = round(255 * strength)
    r, g, b = tint
    return (
        f"color=c=gray:s={lw}x{lh}:r={FPS}:d={seconds:.3f},format=gray,"
        f"noise=c0s=100:c0f=u,lut=c0='if(gt(val,{cut}),{peak},0)',"
        f"scale={w}:{h}:flags=bicubic,gblur=sigma={blur},"
        f"scroll=v={fall}:h={drift},format=gbrp,"
        f"lutrgb=r='val*{r}':g='val*{g}':b='val*{b}'[{label}]"
    )


def mist(label, w, h, seconds, strength=0.35):
    """Big soft cloud shapes drifting sideways."""
    return (
        f"color=c=gray:s=18x32:r={FPS}:d={seconds:.3f},format=gray,"
        f"noise=c0s=100:c0f=u,lut=c0='max(val-118,0)*{strength * 3.5}',"
        f"scale={w}:{h}:flags=bicubic,gblur=sigma=60,"
        f"scroll=h=0.0009:v=-0.0002,format=gbrp[{label}]"
    )


def anim_clip(scene_idx, video, seconds, width, height, out_dir, force):
    """Fit an animated shot (e.g. from tools/ltx_local.py) to the scene: scaled and cropped to fill the frame,
    converted to FPS, and held on its last frame if it is shorter than the scene."""
    path = out_dir / f"scene{scene_idx:02d}.mp4"
    key = fingerprint(hashlib.sha256(video.read_bytes()).hexdigest(), seconds, width, height, FPS, "anim-v1")
    if not force and is_fresh(path, key):
        return path
    frames = round(seconds * FPS)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf",
         f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,crop={width}:{height},"
         f"unsharp=5:5:0.6,fps={FPS},tpad=stop_mode=clone:stop_duration={seconds:.3f},setsar=1",
         "-frames:v", str(frames), "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         str(path)])
    mark(path, key)
    return path


REACT_RING = {"male": (30, 107, 255), "female": (255, 79, 160)}


def react_circles(scene, out_dir, width, height, genders, scene_idx=0, faces_json=None):
    """Reaction circles for a panel (the listener's face in a ringed circle at the side, as in manga dubs).

    A scene lists them as "react": [{"who": "itsuki", "face": "sweat", "side": "r"}, ...]; the face picture is
    out_dir/faces/<who>_<face>.png (tools/draw_faces.py draws them). The ring is blue for male speakers and pink for
    female ones (`genders`: who -> "male"/"female"). Circles stack down the right and left edges, alternating sides
    unless "side" is given. Returns [(circle_png, x, y)], top-left corners in video pixels; missing faces are skipped.

    Circles are REACT_SIZE of the frame height across (channel owner: a little bigger than they were). With the
    panel's faces (`faces_json`, tools/face_boxes.py), each circle slides up or down its edge, or to the other edge,
    so it never covers a character's face at any moment of the Ken Burns move; only when no clean spot exists at all
    does it drop back to the old, smaller size, and then to the spot that covers the least."""
    out = []
    ring = max(6, round(height * 0.009))
    used = {"l": 0, "r": 0}
    faces = react_face_blocks(faces_json, scene_idx, width, height) if faces_json else []
    taken = []
    for n, item in enumerate(scene.get("react") or []):
        face = out_dir / "faces" / f"{item['who']}_{item.get('face', 'neutral')}.png"
        if not face.exists():
            print(f"  (no face {face.name} for a reaction circle; skipped)")
            continue
        side = item.get("side") or ("r" if n % 2 == 0 else "l")
        r, side, x, y = react_spot(side, used, faces, taken, width, height, ring)
        taken.append((x, y, x + 2 * r + 2 * ring, y + 2 * r + 2 * ring))
        png = out_dir / "faces" / "circles" / f"{face.stem}_{r}_v3.png"
        if not png.exists() or png.stat().st_mtime < face.stat().st_mtime:
            from PIL import Image, ImageDraw, ImageOps
            png.parent.mkdir(parents=True, exist_ok=True)
            d = 2 * r
            src = Image.open(face).convert("RGB")
            # the whole face, hair to chin: faces are drawn as head-and-shoulders portraits, head on top (a tighter
            # crop cut off the mouth and chin, leaving only the eyes)
            side_px = round(min(src.size) * 0.84)
            left = (src.width - side_px) // 2
            top = round(min(src.size) * 0.01)
            img = src.crop((left, top, left + side_px, top + side_px)).resize((d, d), Image.LANCZOS)
            mask = Image.new("L", (d * 4, d * 4), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
            mask = mask.resize((d, d), Image.LANCZOS)
            full = d + 2 * ring
            out_img = Image.new("RGBA", (full * 4, full * 4), (0, 0, 0, 0))
            dr = ImageDraw.Draw(out_img)
            dr.ellipse((0, 0, full * 4 - 1, full * 4 - 1), fill=(20, 20, 20, 255))
            dr.ellipse((8, 8, full * 4 - 9, full * 4 - 9), fill=REACT_RING.get(genders.get(item["who"]), (255, 255, 255)) + (255,))
            out_img = out_img.resize((full, full), Image.LANCZOS)
            out_img.paste(img, (ring, ring), mask)
            out_img.save(png)
        out.append((png, x, y))
    return out


REACT_SIZE = 0.27       # circle diameter as a share of the frame height (was 0.21)
REACT_SIZE_OLD = 0.21   # fallback when a panel has no clean spot for the bigger circle


def react_face_blocks(faces_json, scene_idx, width, height):
    """Frame-pixel boxes a reaction circle must not cover: every face over 3% of the frame height, grown to take in
    the hair and chin, through the whole Ken Burns move (kb_box)."""
    try:
        found = json.loads(Path(faces_json).read_text())
    except (OSError, ValueError):
        return []
    out = []
    for x0, y0, x1, y1, _ in found.get("faces", []):
        w, h = x1 - x0, y1 - y0
        if h < 0.03:
            continue
        grown = (max(0, x0 - 0.15 * w), max(0, y0 - 0.35 * h), min(1, x1 + 0.15 * w), min(1, y1 + 0.15 * h))
        out.append(kb_box(grown, scene_idx, width, height))
    return out


def react_spot(side, used, faces, taken, width, height, ring):
    """(radius, side, x, y) for the next circle: the usual place first (down from the top of its edge), else the
    nearest spot along that edge, then the other edge, that clears every face and earlier circle; else the old size;
    else the spot that covers the least."""
    def cover(box):
        total = 0
        for f in faces + taken:
            w = min(box[2], f[2]) - max(box[0], f[0])
            h = min(box[3], f[3]) - max(box[1], f[1])
            if w > 0 and h > 0:
                total += w * h
        return total

    best = None
    for size in (REACT_SIZE, REACT_SIZE_OLD):
        r = round(height * size / 2)
        full = 2 * r + 2 * ring
        for k, sd in enumerate((side, "l" if side == "r" else "r")):
            x = width - full - round(width * 0.018) if sd == "r" else round(width * 0.018)
            home = round(height * 0.12) + used[sd] * (full + round(height * 0.025))
            ys = sorted(range(round(height * 0.03), height - full - round(height * 0.03) + 1, round(height * 0.02)),
                        key=lambda y: abs(y - home))
            for y in ys:
                c = cover((x - 8, y - 8, x + full + 8, y + full + 8))
                score = (c, size != REACT_SIZE, k, abs(y - home))
                if best is None or score < best[0]:
                    best = (score, r, sd, x, y)
                if c == 0:
                    break
        if best[0][0] == 0:
            break
    _, r, sd, x, y = best
    used[sd] += 1
    return r, sd, x, y


def react_preview(image, circles, width, height, out_path):
    """The panel as the viewer sees it (scaled to the frame, circles on top), for placing speech bubbles."""
    from PIL import Image, ImageOps
    base = ImageOps.fit(Image.open(image).convert("RGB"), (width, height), Image.LANCZOS).convert("RGBA")
    for png, x, y in circles:
        c = Image.open(png).convert("RGBA")
        base.alpha_composite(c, (x, y))
    base.convert("RGB").save(out_path)
    return out_path


def ken_burns_clip(scene_idx, image, seconds, width, height, out_dir, force, fx=None, circles=()):
    fx = FX_DEFAULT if fx is None else fx
    path = out_dir / f"scene{scene_idx:02d}.mp4"
    key = fingerprint(hashlib.sha256(image.read_bytes()).hexdigest(), seconds, width, height, FPS, fx, "fx-v1",
                      [(hashlib.sha256(p.read_bytes()).hexdigest(), x, y) for p, x, y in circles])
    if not force and is_fresh(path, key):
        return path
    frames = round(seconds * FPS)
    src_w = int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width", "-of", "csv=p=0",
                                str(image)], check=True, capture_output=True, text=True).stdout.split()[0])
    sharpen = ",unsharp=5:5:0.8" if src_w < width else ""
    zoom = 0.10
    # Alternate between zooming in and out, and drift in a different direction each scene.
    if scene_idx % 2 == 0:
        z = f"1+{zoom}*on/{frames}"
    else:
        z = f"1+{zoom}-{zoom}*on/{frames}"
    drift = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)][scene_idx % 5]
    x = f"(iw-iw/zoom)/2+{drift[0]}*(iw-iw/zoom)/2*(on/{frames}-0.5)"
    y = f"(ih-ih/zoom)/2+{drift[1]}*(ih-ih/zoom)/2*(on/{frames}-0.5)"
    # Upscale 2x before zoompan: it rounds the crop to whole pixels, which jitters at low res.
    graph = [
        f"[0:v]scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,"
        f"crop={width}:{height}{sharpen},scale={width * 2}:{height * 2}:flags=lanczos,"
        f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={width}x{height}:fps={FPS},format=gbrp[base]"
    ]
    layers = []
    w, h = width, height
    if "snow" in fx or "blizzard" in fx:
        fast = 2 if "blizzard" in fx else 1
        graph.append(particles("far", w, h, seconds, 6, 0.01, 1.2, -0.0022 * fast, 0.0006 * fast, strength=0.75))
        graph.append(particles("near", w, h, seconds, 12, 0.01, 3, -0.0045 * fast, 0.0012 * fast))
        layers += ["far", "near"]
    if "embers" in fx:
        graph.append(particles("embers", w, h, seconds, 8, 0.01, 1.6, 0.0035, -0.0006,
                               tint=(1, 0.55, 0.15)))
        layers.append("embers")
    if "mist" in fx:
        graph.append(mist("mist", w, h, seconds))
        layers.append("mist")
    prev = "[base]"
    for i, layer in enumerate(layers):
        graph.append(f"{prev}[{layer}]blend=all_mode=screen[l{i}]")
        prev = f"[l{i}]"
    post = ["format=yuv420p"]
    brightness = []
    if "pulse" in fx:  # slow breathing glow
        brightness.append("0.045*sin(2*PI*t/1.8)")
    if "impact" in fx:  # white flash shortly after the scene starts, fading fast
        brightness.append("0.4*exp(-5*(t-0.5))*gte(t,0.5)")
    if brightness:
        post.append(f"eq=brightness='{'+'.join(brightness)}':eval=frame")
    shake = 0
    if "shake" in fx:
        shake = 7
    if "impact" in fx:
        shake = 18
    if shake:
        # Jitter a slightly smaller crop around the frame; impact shake dies down after the hit.
        amp = f"{shake}*exp(-1.5*max(t-0.5,0))" if "impact" in fx else str(shake)
        m = shake * 2
        post.append(f"crop=w=iw-{m * 2}:h=ih-{m * 2}:x='{m}+{amp}*sin(t*37)':y='{m}+{amp}*sin(t*29+1)',"
                    f"scale={width}:{height}")
    post.append("vignette=angle=PI/6")
    inputs = ["-i", str(image)]
    if circles:
        graph.append(f"{prev}{','.join(post)}[pre]")
        prev = "[pre]"
        for k, (png, x, y) in enumerate(circles):
            # each circle pops in a moment after the panel appears, one after another
            inputs += ["-loop", "1", "-t", f"{seconds:.3f}", "-i", str(png)]
            t0 = 0.35 + 0.25 * k
            graph.append(f"[{k + 1}:v]format=rgba,fade=in:st={t0:.2f}:d=0.25:alpha=1[c{k}]")
            graph.append(f"{prev}[c{k}]overlay={x}:{y}:format=auto[o{k}]")
            prev = f"[o{k}]"
        graph.append(f"{prev}format=yuv420p[out]")
    else:
        graph.append(f"{prev}{','.join(post)}[out]")
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(graph), "-map", "[out]",
         "-frames:v", str(frames), "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", str(path)])
    mark(path, key)
    print(f"  clip {scene_idx + 1} done ({seconds:.1f}s, fx: {', '.join(fx) or 'none'})")
    return path


def ass_time(t):
    cs = round(t * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def motion_clip(scene_idx, page, seconds, words, out_dir, force, scene=None):
    """Render scene `scene_idx` of a canvas page (see motion/lib.js) to an MP4.

    `scene` is this scene's entry from the script; it is part of the cache key, because comic pages read
    their layout from script.json at render time."""
    path = out_dir / f"scene{scene_idx:02d}.mp4"
    words_path = out_dir / f"scene{scene_idx:02d}.words.json"
    words_path.write_text(json.dumps(words))
    root = Path(__file__).parent
    sources = [page, *sorted((root / "motion").rglob("*.js")), *sorted(page.parent.glob("fankit.json"))]
    key = fingerprint([hashlib.sha256(p.read_bytes()).hexdigest() for p in sources], round(seconds, 3), words, FPS, scene)
    if not force and is_fresh(path, key):
        return path
    run(["node", str(root / "motion" / "render.js"), str(page), str(scene_idx), f"{seconds:.3f}", str(FPS),
         str(path), str(words_path)])
    mark(path, key)
    print(f"  motion clip {scene_idx + 1} done ({seconds:.1f}s)")
    return path


def ass_color(hex_rgb, alpha=0):
    """'#RRGGBB' -> ASS '&HAABBGGRR'."""
    r, g, b = hex_rgb[1:3], hex_rgb[3:5], hex_rgb[5:7]
    return f"&H{alpha:02X}{b}{g}{r}".upper()


CAPTION = {
    "font": "Inter Display Black",
    "base": "#FFFFFF",      # words not yet spoken / already spoken
    "active": "#FFC83D",    # the word being spoken right now
    "keyword": "#8FE3FF",   # names and skills listed in the script's "keywords"
    "max_chars": 16,        # keep chunks short so they read at a glance
    "max_words": 3,
    "size": 0.058,          # font size as a fraction of video height
    "margin": 0.27,         # distance from the bottom as a fraction of video height
}


def chunk_words(words, max_chars, max_words=3):
    """Group words into short caption chunks, breaking early at sentence ends."""
    chunks, cur = [], []
    for w in words:
        if cur and (len(" ".join(x[0] for x in cur + [w])) > max_chars or len(cur) >= max_words):
            chunks.append(cur)
            cur = []
        cur.append(w)
        if w[0][-1] in ".?!:":
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


def clean_word(word):
    return word.strip(",.;:\"").upper()


def write_captions(scene_words, scene_starts, width, height, path, keywords=(), title=None, style=None):
    # A script can restyle captions with "caption": {"font", "base", "active", "keyword", "max_chars"}.
    cap = {**CAPTION, **(style or {})}
    keys = {k.upper() for k in keywords}
    size = round(height * cap["size"])
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{cap["font"]},{size},{ass_color(cap["base"])},&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,{round(size * 0.11)},{round(size * 0.07)},2,70,70,{round(height * cap['margin'])},1
Style: Title,{cap["font"]},{round(height * 0.085)},{ass_color(cap["base"])},&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,6,0,1,{round(height * 0.006)},{round(height * 0.004)},8,60,60,{round(height * 0.11)},1
Style: Sub,{cap["font"]},{round(height * 0.03)},{ass_color(cap["active"])},&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,8,0,1,{round(height * 0.0035)},{round(height * 0.003)},8,60,60,{round(height * 0.205)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    if title:
        main, _, sub = title.partition(":")
        fade = r"{\fad(250,400)\blur0.6}"
        pop = r"{\fad(250,400)\blur0.6\fscx130\fscy130\t(0,350,\fscx100\fscy100)}"
        lines.append(f"Dialogue: 1,{ass_time(0.15)},{ass_time(3.4)},Title,,0,0,0,,{pop}{main.strip().upper()}")
        if sub.strip():
            lines.append(f"Dialogue: 1,{ass_time(0.45)},{ass_time(3.4)},Sub,,0,0,0,,{fade}{sub.strip().upper()}")

    def colored(chunk, active_idx):
        parts = []
        for j, (w, _, _) in enumerate(chunk):
            word = clean_word(w)
            if j == active_idx:
                color = cap["active"]
            elif word.strip("'!?") in keys:
                color = cap["keyword"]
            else:
                color = cap["base"]
            parts.append(f"{{\\1c{ass_color(color)}}}{word}")
        return " ".join(parts)

    for words, offset in zip(scene_words, scene_starts):
        chunks = chunk_words(words, cap["max_chars"], cap["max_words"])
        for c, chunk in enumerate(chunks):
            # Hold the chunk until the next one starts so captions never blink off mid-sentence.
            chunk_end = chunks[c + 1][0][1] if c + 1 < len(chunks) else chunk[-1][2] + 0.35
            for j, (_, w_start, _) in enumerate(chunk):
                start = offset + w_start
                end = offset + (chunk[j + 1][1] if j + 1 < len(chunk) else chunk_end)
                # The whole chunk pops in on its first word; later words only change colour.
                fx = r"{\blur0.8\fscx82\fscy82\t(0,90,\fscx106\fscy106)\t(90,170,\fscx100\fscy100)}" if j == 0 \
                    else r"{\blur0.8}"
                lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Cap,,0,0,0,,{fx}{colored(chunk, j)}")
    path.write_text(header + "\n".join(lines) + "\n")


def wrap_text(text, width):
    """Break text into lines of at most `width` characters, on spaces."""
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + ([cur] if cur else [])


# A bell outline (two sub-paths: body and clapper) in a 100x100 box, for the subscribe reminder.
BELL = "m 50 4 b 30 4 20 22 20 44 l 20 64 l 8 78 l 92 78 l 80 64 l 80 44 b 80 22 70 4 50 4 m 38 83 b 38 98 62 98 62 83 l 38 83"


def button_events(scene, lines, start, dur, width, height):
    """Call-to-action buttons that pop in over a scene: "buttons": [{"text": "SUBSCRIBE", "line": 1, "delay": 1.5,
    "x": 0.5, "y": 0.8, "fill": "#E62117", "ink": "#FFFFFF", "press": 1.2, "pressed": "SUBSCRIBED", "pressed_fill": "#606060"}]
    or {"icon": "bell", ...}. Each appears `delay` seconds after line `line` starts and stays until the scene ends;
    "press" swaps it to its pressed look that many seconds later, as if clicked."""
    out = []
    pop = r"\fscx0\fscy0\t(0,160,\fscx118\fscy118)\t(160,280,\fscx100\fscy100)"
    end = start + dur - 0.1
    for b in scene.get("buttons", []):
        t0 = start + lines[b.get("line", 0)][2] + b.get("delay", 0.0)
        x, y = b.get("x", 0.5) * width, b.get("y", 0.8) * height
        if b.get("icon") == "bell":
            k = round(height * b.get("size", 0.11))  # drawn at 100 units -> k pixels
            swing = "".join(f"\\t({i * 140},{(i + 1) * 140},\\frz{a})" for i, a in enumerate((16, -16, 12, -10, 6, 0)))
            out.append(f"Dialogue: 2,{ass_time(t0)},{ass_time(end)},Icon,,0,0,0,,{{\\pos({x:.0f},{y:.0f})\\org({x:.0f},{y - k / 2:.0f})"
                       f"\\fscx{k}\\fscy{k}\\fad(100,100)\\p1{swing}}}{BELL}{{\\p0}}")
            continue
        looks = [(t0, b.get("press") and t0 + b["press"], b["text"], b.get("fill", "#E62117"), b.get("ink", "#FFFFFF"), pop)]
        if b.get("press"):
            squash = r"\fscx88\fscy88\t(0,140,\fscx100\fscy100)"
            looks.append((t0 + b["press"], None, b.get("pressed", b["text"]), b.get("pressed_fill", "#606060"),
                          b.get("pressed_ink", "#FFFFFF"), squash))
        for a, z, text, fill, ink, anim in looks:
            c = f"\\1c{ass_color(ink)}\\3c{ass_color(fill)}\\4c{ass_color(fill)}"
            out.append(f"Dialogue: 2,{ass_time(a)},{ass_time(z or end)},Btn,,0,0,0,,{{\\pos({x:.0f},{y:.0f}){c}{anim}}}{text}")
    return out


def oval_path(a, b):
    """An ASS drawing of an ellipse with radii a, b, in the box (0, 0)-(2a, 2b)."""
    k = 0.5523
    r = lambda v: f"{v:.1f}"
    pts = [(a, 0), (a + k * a, 0), (2 * a, b - k * b), (2 * a, b), (2 * a, b + k * b), (a + k * a, 2 * b), (a, 2 * b),
           (a - k * a, 2 * b), (0, b + k * b), (0, b), (0, b - k * b), (a - k * a, 0), (a, 0)]
    out = f"m {r(a)} 0 b"
    for x, y in pts[1:]:
        out += f" {r(x)} {r(y)}"
    return out


def oval_size(text, size, font_file):
    """Rows of words and the half-width/half-height of the oval that holds them."""
    # short lines wrap narrow, like a comic bubble; long ones wrap wider so the oval stays low (at most ~3-4 rows)
    rows = wrap_text(text.upper(), min(40, max(18, round(len(text) / 3.2))))
    try:  # measure the words when Pillow is installed; else Comic Neue Bold capitals average ~0.56 em
        from PIL import ImageFont
        f = ImageFont.truetype(str(font_file), size)
        w = max(f.getlength(row) for row in rows)
    except (ImportError, OSError):
        w = max(len(row) for row in rows) * size * 0.56
    h = len(rows) * size * 1.08
    return rows, w / 2 * 1.2 + size * 0.55, h / 2 * 1.22 + size * 0.5


OVAL_X = {"l": 0.0, "c": 0.5, "r": 1.0}  # l and r hug the panel's edge (clamped just inside it)


def oval_center(side, a, b, width, height, edge):
    """Where an oval goes for a side code: "l"/"c"/"r" (bottom row) or "tl"/"tc"/"tr"/"bl"/"bc"/"br"."""
    row, col = (side[0], side[1]) if len(side) == 2 else ("t" if side == "t" else "b", "c" if side in "tb" else side)
    x = min(max(width * OVAL_X.get(col, 0.5), a + edge + 12), width - a - edge - 12)
    y = height * 0.045 + b + edge if row == "t" else height * 0.955 - b
    return x, y


def detail_map(image, gw=96, gh=54):
    """How much an oval would hide in each part of a panel, on a gw x gh grid: skin (faces, hands), which flat cel
    shading leaves with few lines, counts most; then line-art edges (eyes, hair, objects), weighted toward the middle
    of the picture, where the action usually is. None if the image can't be read."""
    W, H = gw * 2, gh * 2
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(image), "-vf", f"scale={W}:{H}:flags=area,format=rgb24",
                              "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    except (subprocess.CalledProcessError, OSError):
        return None
    if len(raw) < W * H * 3:
        return None
    lum = [[0.0] * W for _ in range(H)]
    skin = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            r, g, b = raw[(y * W + x) * 3:(y * W + x) * 3 + 3]
            lum[y][x] = 0.3 * r + 0.59 * g + 0.11 * b
            # anime skin: light, warm, red > green > blue but not a strong orange or a gray
            skin[y][x] = int(r > 135 and r > g > b and r - b > 25 and r - b < 120 and g > 90)
    edge = lambda x, y: abs(lum[y][min(x + 1, W - 1)] - lum[y][x]) + abs(lum[min(y + 1, H - 1)][x] - lum[y][x])
    cell_e = [[sum(edge(2 * i + dx, 2 * j + dy) for dx in (0, 1) for dy in (0, 1)) / 4 for i in range(gw)] for j in range(gh)]
    cell_s = [[sum(skin[2 * j + dy][2 * i + dx] for dx in (0, 1) for dy in (0, 1)) / 4 for i in range(gw)] for j in range(gh)]
    import math
    out = []
    for j in range(gh):
        row = []
        for i in range(gw):
            near = [(jj, ii) for jj in range(max(0, j - 1), min(gh, j + 2)) for ii in range(max(0, i - 1), min(gw, i + 2))]
            e = sum(cell_e[jj][ii] for jj, ii in near) / len(near)
            sk = max(cell_s[jj][ii] for jj, ii in near)  # a little margin around faces and hands
            u, v = (i + 0.5) / gw, (j + 0.5) / gh
            row.append(e * (0.5 + math.exp(-((u - 0.5) / 0.3) ** 2 - ((v - 0.45) / 0.4) ** 2)) + 160 * sk)  # faces and hands cost most: a bubble must never cover them
        out.append(row)
    return out


def oval_cost(dmap, x, y, a, b, width, height, top):
    """How much an oval at (x, y) would hide; a top-row oval costs a little more (bubbles read best low)."""
    gh, gw = len(dmap), len(dmap[0])
    vals = []
    for j in range(max(0, int((y - b) / height * gh)), min(gh, int((y + b) / height * gh) + 1)):
        for i in range(max(0, int((x - a) / width * gw)), min(gw, int((x + a) / width * gw) + 1)):
            cx, cy = (i + 0.5) / gw * width, (j + 0.5) / gh * height
            if ((cx - x) / a) ** 2 + ((cy - y) / b) ** 2 <= 1:
                vals.append(dmap[j][i])
    if not vals:
        return 0.0
    vals.sort()
    # the average, plus the busiest part under the oval: covering even part of a face or a hand costs a lot
    return (sum(vals) / len(vals) + vals[int(len(vals) * 0.9)]) * (1.3 if top else 1.0)


def pick_oval_side(dmap, text, wanted, taken, size, font_file, width, height, edge):
    """The emptiest corner for this line's oval. `wanted` narrows it: "l"/"c"/"r" keeps that column (top or bottom
    row, whichever is emptier), a two-letter code ("tl", "br", ...) is used as is. Spots in `taken` (other speakers'
    in this panel) are skipped while another spot is free."""
    if wanted and len(wanted) == 2:
        return wanted
    _, a, b = oval_size(text, size, font_file)
    # a speaker's own side first; the middle (often the empty gap between two people in a shared shot) costs a
    # little more, since a lone character usually stands there
    cols = [wanted, "c"] if wanted in ("l", "r") else [wanted] if wanted == "c" else ["l", "r", "c"]
    spots = [r + c for c in cols for r in "bt"]
    free = [s for s in spots if s not in taken] or spots
    return min(free, key=lambda s: oval_cost(dmap, *oval_center(s, a, b, width, height, edge), a, b, width, height,
                                             s[0] == "t") * (1.15 if s[1] == "c" else 1.0))


def oval_events(text, ink, t0, t1, side, width, height, size, edge, font_file):
    """One spoken line as a white oval speech bubble (black outline, no tail) with the words in `ink`, at `side`:
    "l"/"c"/"r" near the bottom of the panel, or a two-letter spot such as "tl" (top left) or "br" (bottom right)."""
    rows, a, b = oval_size(text, size, font_file)
    x, y = side if isinstance(side, tuple) else oval_center(side, a, b, width, height, edge)
    fx = "\\fad(120,100)"
    out = []
    for layer, (rad_a, rad_b, colour) in enumerate(((a + edge, b + edge, "&H00141414&"), (a, b, "&H00FFFFFF&"))):
        out.append(f"Dialogue: {layer},{ass_time(t0)},{ass_time(t1)},Oval,,0,0,0,,{{\\pos({x - rad_a:.0f},{y - rad_b:.0f})"
                   f"\\1c{colour}{fx}\\p1}}{oval_path(rad_a, rad_b)}{{\\p0}}")
    out.append(f"Dialogue: 2,{ass_time(t0)},{ass_time(t1)},Say,,0,0,0,,{{\\pos({x:.0f},{y:.0f})\\fs{size}\\1c{ass_color(ink)}\\3c{ass_color(ink)}\\bord{max(1, size // 40)}{fx}}}"
               + "\\N".join(rows))
    return out


BUBBLE_WARNINGS = []  # lines whose bubble found no spot clear of every face (filled by write_boxes)
FACE_TOOL = Path(__file__).parent / "tools" / "face_boxes.py"
IMAGEGEN_PY = Path.home() / ".venvs" / "imagegen" / "bin" / "python"


def detect_faces(out_dir, n_scenes):
    """sceneNN.faces.json for every panel (tools/face_boxes.py, run in the image venv); False if it can't run."""
    missing = [i for i in range(n_scenes) if not (out_dir / f"scene{i:02d}.faces.json").exists()
               or (out_dir / f"scene{i:02d}.faces.json").stat().st_mtime < (out_dir / f"scene{i:02d}.png").stat().st_mtime]
    if not missing:
        return True
    if not IMAGEGEN_PY.exists():
        print("  WARNING: no image venv for the face detector; bubbles are placed without it")
        return False
    print(f"Finding faces in {len(missing)} panels (speech bubbles must never cover one)...")
    subprocess.run([str(IMAGEGEN_PY), str(FACE_TOOL), str(out_dir)] + [str(i) for i in missing], check=True)
    return True


def kb_box(box, scene_idx, width, height):
    """A rectangle of the panel (fractions) as it moves during the scene's Ken Burns zoom (ken_burns_clip): the
    smallest frame-pixel box that holds it at every moment."""
    iw, ih = 2 * width, 2 * height
    dx, dy = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)][scene_idx % 5]
    xs, ys = [], []
    for t in (0, 0.25, 0.5, 0.75, 1):
        z = 1 + 0.10 * t if scene_idx % 2 == 0 else 1.10 - 0.10 * t
        x0 = (iw - iw / z) / 2 + dx * (iw - iw / z) / 2 * (t - 0.5)
        y0 = (ih - ih / z) / 2 + dy * (ih - ih / z) / 2 * (t - 0.5)
        for u in (box[0], box[2]):
            xs.append((iw * u - x0) * z / 2)
        for v in (box[1], box[3]):
            ys.append((ih * v - y0) * z / 2)
    return min(xs), min(ys), max(xs), max(ys)


def bubble_blocks(faces_json, scene_idx, circles, width, height):
    """Where a speech bubble may never go in this panel, and where it shouldn't: (hard, soft) lists of frame-pixel
    rectangles. Hard: every face big enough to matter (over 4% of the frame height), grown to take in the hair above
    it and the chin below, through the whole Ken Burns move, plus the reaction circles. Soft: small background faces
    and hands."""
    hard, soft = [], []
    try:
        found = json.loads(Path(faces_json).read_text())
    except (OSError, ValueError):
        found = {}
    for x0, y0, x1, y1, _ in found.get("faces", []):
        w, h = x1 - x0, y1 - y0
        grown = (max(0, x0 - 0.22 * w), max(0, y0 - 0.5 * h), min(1, x1 + 0.22 * w), min(1, y1 + 0.2 * h))
        bx = kb_box(grown, scene_idx, width, height)
        (hard if h >= 0.04 else soft).append(bx)
    for x0, y0, x1, y1, _ in found.get("hands", []):  # hands usually hold the key object (a ring box, a letter)
        w, h = x1 - x0, y1 - y0
        soft.append(kb_box((max(0, x0 - 0.3 * w), max(0, y0 - 0.3 * h), min(1, x1 + 0.3 * w), min(1, y1 + 0.3 * h)),
                           scene_idx, width, height))
    if not hard:  # a close-up of an object (the tin, the omurice): keep the middle of the picture, where it sits, clear
        soft.append(kb_box((0.25, 0.25, 0.75, 0.85), scene_idx, width, height))
    for png, x, y in circles or ():
        try:
            from PIL import Image
            s = Image.open(png).size[0]
        except (ImportError, OSError):
            s = round(height * 0.23)
        hard.append((x - 10, y - 10, x + s + 10, y + s + 10))
    return hard, soft


def oval_overlap(x, y, a, b, rects):
    """The share of an oval (centre x, y, radii a, b) lying inside any of the rectangles."""
    if not rects:
        return 0.0
    inside = total = 0
    for j in range(-6, 7):
        for i in range(-10, 11):
            u, v = i / 10, j / 6
            if u * u + v * v > 1:
                continue
            px, py = x + u * a, y + v * b
            total += 1
            inside += any(r[0] <= px <= r[2] and r[1] <= py <= r[3] for r in rects)
    return inside / total


def pick_oval_spot(dmap, text, wanted, prefer, size, font_file, width, height, edge, hard, soft):
    """The best place for one line's oval: never on a face (hard), as little as possible on hands, small faces and
    busy detail, near the top or bottom edge, on the speaker's side when `wanted` gives one ("l"/"r"), and close to
    where this speaker's last bubble in the panel was (`prefer`). A line that doesn't fit anywhere at full size is
    set smaller (down to 78%). Returns (x, y, size, overlap): overlap > 0 means no clean spot exists (redraw the
    panel with more empty space)."""
    best = None
    for scale in (1.0, 0.88, 0.78):
        sz = round(size * scale)
        _, a, b = oval_size(text, sz, font_file)
        mx, top, bot = a + edge + 12, height * 0.045 + b + edge, height * 0.955 - b
        cands = [(mx + (width - 2 * mx) * i / 10, top + (bot - top) * j / 6) for i in range(11) for j in range(7)]
        corner = wanted and len(wanted) == 2  # "tl", "br", ...: a fix by hand after an audit
        if corner:  # that row only, as close to that side as the bubble's width allows
            cands = [(x, y) for x, y in cands if (y < height / 2) == (wanted[0] == "t")]
        for x, y in cands:
            over = oval_overlap(x, y, a, b, hard)
            cost = oval_cost(dmap, x, y, a, b, width, height, False) if dmap else 0.0
            cost += 2500 * oval_overlap(x, y, a, b, soft)
            edge_dist = min(y - top, bot - y) / max(1.0, (bot - top) / 2)  # 0 at the top/bottom edge, 1 in the middle
            cost *= 1 + 0.5 * edge_dist
            if wanted in ("l", "r") and (x < width / 2) != (wanted == "l"):
                cost *= 1.35
            if corner:
                cost = (cost + 1.0) * (1 + 20 * abs(x - {"l": 0, "c": width / 2, "r": width}[wanted[1]]) / width)
            if prefer:
                cost *= 1 + 0.25 * min(1.0, abs(x - prefer[0]) / width + abs(y - prefer[1]) / height)
            key = (over > 0, over, cost)
            if best is None or key < best[0]:
                best = (key, (x, y, sz, over))
        if best[0][0] is False:
            break
    return best[1]


def write_boxes(scenes, scene_lines, scene_starts, durations, width, height, path, style=None, narrators=("narrator",),
                images=None, blocks=None):
    """Manga-dub captions: each line in a white box with a black border, shown while it is spoken.

    Narration sits in a box at the top of the panel; dialogue in a box near the bottom, on the speaker's side if the
    scene gives one ("pos": {"daichi": "l"}), else centred. "pos": {"narrator": "b"} moves that panel's narration to the
    bottom, for a panel whose face sits at the top. scene_lines are each scene's [who, text, start, end].

    With "bubbles": {"male": ["ren", ...], "female": ["hikari", ...]} in the caption style, dialogue is drawn in a white
    oval with a black outline and no tail instead of a box, its words blue for male speakers and pink for female ones
    ("male_ink" / "female_ink" change the colours). Narration keeps its box. With `images` (each scene's picture), an
    oval goes wherever the panel is emptiest (a corner or edge with no faces, hands or key objects), within the
    speaker's column if "pos" gives one; each speaker keeps one spot per panel.
    """
    cap = {"font": "Comic Neue", "size": 0.04, **(style or {})}
    size = round(height * cap["size"])
    pad = round(size * 0.5)
    edge = max(2, round(height * 0.0035))
    # BorderStyle 4 draws one box (BackColour) around the whole event, padded by the outline width; the glyph outline
    # takes the box colour so it disappears. A black box a few pixels larger underneath gives the border.
    box = lambda name, fill, back: (f"Style: {name},{cap['font']},{size},{fill},&H000000FF,{back},{back},-1,0,0,0,"
                                    f"100,100,0.5,0,4,{pad + (edge if name.endswith('Edge') else 0)},0,5,0,0,0,1")
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{box("BoxEdge", "&HFF000000", "&H00000000")}
{box("Box", "&H00141414", "&H00FFFFFF")}
Style: Btn,{cap['font']},{round(size * 1.25)},&H00FFFFFF,&H000000FF,&H001721E6,&H001721E6,-1,0,0,0,100,100,1,0,4,{round(pad * 0.9)},0,5,0,0,0,1
Style: Icon,Arial,20,&H0033CCFF,&H000000FF,&H00141414,&H00000000,0,0,0,0,100,100,0,0,1,{edge + 2},0,5,0,0,0,1
Style: Oval,Arial,20,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Say,{cap['font']},{round(size * 1.5)},&H00141414,&H000000FF,&H00000000,&H00000000,-1,-1,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    xs = {"l": 0.3, "c": 0.5, "r": 0.7}
    bub = cap.get("bubbles") or {}
    bubble_ink = {**{w: cap.get("male_ink", "#1238E0") for w in bub.get("male", [])},
                  **{w: cap.get("female_ink", "#E8188F") for w in bub.get("female", [])}}
    font_file = Path(cap.get("fonts_dir", "assets/fonts")) / cap.get("font_file", "ComicNeue-Bold.ttf")
    for k, (scene, lines, start, dur) in enumerate(zip(scenes, scene_lines, scene_starts, durations)):
        spoken = [l for l in lines if re.search(r"[A-Za-z0-9]", l[1])]
        dmap = detail_map(images[k]) if images and bubble_ink and any(bubble_ink.get(l[0]) for l in spoken) else None
        spots = {}
        for j, (who, text, a, _) in enumerate(spoken):
            # Each box stays up until the next line starts (the last one until the scene fades out).
            t0, t1 = start + a, start + (spoken[j + 1][2] if j + 1 < len(spoken) else dur - 0.15)
            narr = who in narrators
            ink = None if narr else bubble_ink.get(who)
            if ink:
                side = scene.get("pos", {}).get(who, "c")
                say = round(size * 1.5)
                if blocks is not None:
                    hard, soft = blocks[k]
                    x, y, say, over = pick_oval_spot(dmap, text, side if side != "c" else None, spots.get(who),
                                                     say, font_file, width, height, edge, hard, soft)
                    spots[who] = (x, y)
                    side = (x, y)
                    if over > 0:
                        BUBBLE_WARNINGS.append(f"panel {k}: \"{text[:40]}\" touches a face ({over:.0%} of the bubble)")
                elif dmap:
                    if who not in spots:
                        spots[who] = pick_oval_side(dmap, text, scene.get("pos", {}).get(who), set(spots.values()),
                                                    say, font_file, width, height, edge)
                    side = spots[who]
                events += oval_events(text, ink, t0, t1, side, width, height, say, edge, font_file)
                continue
            rows = wrap_text(text.upper(), 46 if narr else 34)
            h_box = len(rows) * size * 1.18 + 2 * pad
            side = scene.get("pos", {}).get(who, "c")
            top = (narr and side != "b") or side == "t"  # "t": a speaker's box at the top; "b": narration at the bottom
            x = width / 2 if top else width * xs.get(side, 0.5)
            y = (height * 0.035 + h_box / 2) if top else (height * 0.935 - h_box / 2)
            body = "\\N".join(rows)
            fx = f"{{\\pos({x:.0f},{y:.0f})\\fad(120,100)}}"
            events.append(f"Dialogue: 0,{ass_time(t0)},{ass_time(t1)},BoxEdge,,0,0,0,,{fx}{body}")
            events.append(f"Dialogue: 1,{ass_time(t0)},{ass_time(t1)},Box,,0,0,0,,{fx}{body}")
        events += button_events(scene, lines, start, dur, width, height)
    path.write_text(header + "\n".join(events) + "\n")


# --- sound effects & music ---------------------------------------------------

SFX_LIBRARY = Path(__file__).parent / "sfx_library.json"
SFX_DIR = Path(__file__).parent / "assets" / "sfx"


def ensure_sound(name):
    """Return the path of a library sound, generating it with ElevenLabs on first use."""
    spec = json.loads(SFX_LIBRARY.read_text())[name]
    path = SFX_DIR / f"{name}.mp3"
    key = fingerprint(spec)
    if is_fresh(path, key):
        return path
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    body = {"text": spec["prompt"], "duration_seconds": spec["duration"], "prompt_influence": 0.5}
    if spec.get("loop"):
        body["loop"] = True
    r = eleven_post("https://api.elevenlabs.io/v1/sound-generation", body, 180)
    r.raise_for_status()
    path.write_bytes(r.content)
    mark(path, key)
    print(f"  sound '{name}' generated")
    return path


def norm_word(w):
    return "".join(ch for ch in w.lower() if ch.isalnum())


def word_time(words, word, nth=0):
    hits = [w for w in words if norm_word(w[0]) == norm_word(word)]
    if len(hits) <= nth:
        raise ValueError(f"cue word '{word}' not found in narration: {' '.join(w[0] for w in words)}")
    return hits[nth][1]


def sound_cues(scenes, scene_words, starts):
    """Expand each scene's "sfx" list into absolute (time, sound, volume) cues.

    A cue is {"sound": name, "word": w | "at": seconds, "offset": s, "volume": v}, optionally with
    "repeat": n and either "every": s or "until_word": w (+ "until_offset") to spread n hits evenly.
    """
    cues = []
    for scene, words, start in zip(scenes, scene_words, starts):
        for cue in scene.get("sfx", []):
            at = cue.get("at", 0.0)
            if isinstance(at, str):  # "line:N[+/-s]" or "lineend:N[+/-s]" for dialogue scenes
                m = re.match(r"^(line|lineend):(\d+)([+-][\d.]+)?$", at)
                line = scene.get("_line_times", [])[int(m.group(2))] if m and int(m.group(2)) < len(scene.get("_line_times", [])) else None
                at = (line[0] if m.group(1) == "line" else line[1]) + float(m.group(3) or 0) if line else 0.0
            t0 = (word_time(words, cue["word"], cue.get("nth", 0)) if "word" in cue else at)
            t0 += cue.get("offset", 0.0)
            n = cue.get("repeat", 1)
            if "until_word" in cue and n > 1:
                t1 = word_time(words, cue["until_word"]) + cue.get("until_offset", 0.0)
                every = (t1 - t0) / (n - 1)
            else:
                every = cue.get("every", 0.0)
            for k in range(n):
                cues.append((max(0.0, start + t0 + k * every), cue["sound"], cue.get("volume", 0.8)))
    return cues


PIECE = 40  # clips joined per piece: one crossfade chain over a few hundred clips needs more than 14 GB of memory


def xfade_chain(n, durations):
    """Filters crossfading inputs 0..n-1 in order; transition k starts when input k-1's slot ends."""
    filters, prev, offset = [], "[0:v]", 0.0
    for k in range(1, n):
        offset += durations[k - 1]
        filters.append(f"{prev}[{k}:v]xfade=transition=fade:duration={XFADE}:offset={offset:.3f}[v{k}]")
        prev = f"[v{k}]"
    return filters, prev


def join_pieces(clips, durations, work):
    """Crossfade long clip lists PIECE at a time into near-lossless pieces. Each piece keeps its last clip's tail,
    so crossfading the pieces afterwards gives the same video as one long chain. Returns (pieces, piece slots)."""
    work.mkdir(exist_ok=True)
    pieces, slots = [], []
    for j, s in enumerate(range(0, len(clips), PIECE)):
        part, d = clips[s:s + PIECE], durations[s:s + PIECE]
        path = work / f"piece{j:02d}.mp4"
        if not path.exists():
            filters, last = xfade_chain(len(part), d)
            tmp = work / f"piece{j:02d}.tmp.mp4"
            cmd = ["ffmpeg", "-y"] + [x for c in part for x in ("-i", str(c))]
            cmd += ["-filter_complex", ";".join(filters + [f"{last}null[out]"]), "-map", "[out]", "-an",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", str(tmp)]
            run(cmd)
            tmp.replace(path)
            print(f"  piece {j + 1}/{-(-len(clips) // PIECE)} joined")
        pieces.append(path)
        slots.append(sum(d))
    return pieces, slots


def assemble(clips, audios, durations, captions, out_path, cues=(), music=None, fonts_dir=None):
    n = len(clips)
    total = sum(durations)
    vclips, vdurs = (join_pieces(clips, durations, out_path.parent / "pieces") if n > PIECE
                     else (clips, durations))
    nv = len(vclips)
    cmd = ["ffmpeg", "-y"]
    for c in vclips:
        cmd += ["-i", str(c)]
    for a in audios:
        cmd += ["-i", str(a)]
    sounds = sorted({name for _, name, _ in cues})
    sound_idx = {}
    for name in sounds:
        sound_idx[name] = nv + n + len(sound_idx)
        cmd += ["-i", str(ensure_sound(name))]
    music_idx = None
    if music:
        music_idx = nv + n + len(sounds)
        cmd += ["-stream_loop", "-1", "-i", str(ensure_sound(music["sound"]))]
    # Video: chain crossfades (over the pieces, for long videos).
    filters, prev = xfade_chain(nv, vdurs)
    filters.append(f"{prev}ass={captions}" + (f":fontsdir={fonts_dir}" if fonts_dir else "") + "[vout]")
    # Narration: pad each scene's voice to its slot, then concatenate.
    for k in range(n):
        filters.append(f"[{nv + k}:a]aresample=44100,apad,atrim=0:{durations[k]:.3f}[a{k}]")
    filters.append("".join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1[narr]")
    mix = ["[voice]"]
    if music_idx is not None:
        # Music ducks under the voice (sidechain) and fades in/out.
        filters.append("[narr]asplit=2[voice][key]")
        filters.append(f"[{music_idx}:a]aresample=44100,atrim=0:{total:.3f},volume={music.get('volume', 0.22)},"
                       f"afade=t=in:d=1,afade=t=out:st={max(0, total - 2):.3f}:d=2[bed]")
        filters.append("[bed][key]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[music]")
        mix.append("[music]")
    else:
        filters.append("[narr]anull[voice]")
    # Sound effects: one delayed copy per cue.
    uses = {name: [c for c in cues if c[1] == name] for name in sounds}
    for name, hits in uses.items():
        idx = sound_idx[name]
        labels = [f"[{name}{j}]" for j in range(len(hits))]
        filters.append(f"[{idx}:a]aresample=44100,asplit={len(hits)}" + "".join(labels) if len(hits) > 1
                       else f"[{idx}:a]aresample=44100{labels[0]}")
        for j, (t, _, vol) in enumerate(hits):
            ms = round(t * 1000)
            filters.append(f"{labels[j]}volume={vol},adelay={ms}|{ms}[fx_{name}{j}]")
            mix.append(f"[fx_{name}{j}]")
    filters.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,"
                   "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[aout]")
    cmd += ["-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.3f}", str(out_path)]
    run(cmd)
    if vclips is not clips:  # the pieces are only an intermediate (about a gigabyte for a long video)
        for piece in vclips:
            piece.unlink()
        vclips[0].parent.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("script", type=Path)
    parser.add_argument("--images", choices=["fal", "magichour", "pollinations"],
                        default=os.environ.get("IMAGE_PROVIDER", "fal"),
                        help="image generator (default: $IMAGE_PROVIDER or fal)")
    parser.add_argument("--force", action="store_true", help="regenerate all assets")
    parser.add_argument("--captions-only", action="store_true",
                        help="stop after writing captions.ass (check the bubbles with tools/bubble_audit.py first)")
    args = parser.parse_args()

    spec = json.loads(args.script.read_text())
    if spec.get("clips_dir"):  # recorded voice clips live next to the script
        spec["clips_dir"] = str(args.script.parent / spec["clips_dir"])
    name = args.script.parent.name
    # Mirror the project's place under projects/ (e.g. projects/coc/th19 -> output/coc/th19).
    projects_dir = (Path(__file__).parent / "projects").resolve()
    try:
        rel = args.script.parent.resolve().relative_to(projects_dir)
    except ValueError:
        rel = Path(name)
    out_dir = Path(__file__).parent / "output" / rel
    out_dir.mkdir(parents=True, exist_ok=True)
    width, height = spec["width"], spec["height"]
    scenes = spec["scenes"]
    motion = spec.get("visuals") == "motion"
    prompts = [] if motion else [f"{s['image'].format(character=spec['character'])}, {spec['style']}" for s in scenes]

    print(f"Generating narration{'' if motion else ' and images'} for {len(scenes)} scenes...")
    if spec.get("cast"):
        prepare_emotive(spec, out_dir)
    with ThreadPoolExecutor(max_workers=4) as pool:
        if spec.get("cast"):
            jobs = [pool.submit(synthesize_lines, i, scenes[i], spec, out_dir, args.force) for i in range(len(scenes))]
        else:
            jobs = [pool.submit(synthesize, i, scenes, spec["voice_id"], out_dir, args.force) for i in range(len(scenes))]
        if not motion:
            provider = spec.get("images", {}).get("provider", args.images)
            jobs += [pool.submit(generate_image, provider, i, p, width, height, out_dir, args.force)
                     for i, p in enumerate(prompts)]
        for j in jobs:
            j.result()
    if not motion and spec.get("images", {}).get("upscale"):
        upscale_images([out_dir / f"scene{i:02d}.png" for i in range(len(scenes))], width)

    audios = [out_dir / f"scene{i:02d}.mp3" for i in range(len(scenes))]
    pad = spec.get("scene_pad", SCENE_PAD)   # breathing room after each scene's audio
    durations = [probe_duration(a) + pad for a in audios]
    scene_words = [words_from_alignment(json.loads((out_dir / f"scene{i:02d}.timing.json").read_text()))
                   for i in range(len(scenes))]
    starts = [sum(durations[:i]) for i in range(len(scenes))]

    print("Rendering clips...")
    lengths = [durations[i] + (XFADE if i < len(scenes) - 1 else 0) for i in range(len(scenes))]
    bub = (spec.get("caption") or {}).get("bubbles") or {}
    genders = {**{w: "male" for w in bub.get("male", [])}, **{w: "female" for w in bub.get("female", [])}}
    # reaction circles keep clear of every face, so find the faces first
    have_faces = (not motion and any(s.get("react") for s in scenes) and detect_faces(out_dir, len(scenes)))
    circles = [[] if motion else react_circles(s, out_dir, width, height, genders, i,
                                               out_dir / f"scene{i:02d}.faces.json" if have_faces else None)
               for i, s in enumerate(scenes)]
    # speech bubbles are placed on the panel as seen, so they keep clear of the reaction circles
    bubble_images = [react_preview(out_dir / f"scene{i:02d}.png", circles[i], width, height,
                                   out_dir / f"scene{i:02d}.react.png") if circles[i] else out_dir / f"scene{i:02d}.png"
                     for i in range(len(scenes))]
    if motion:
        page = args.script.parent / spec.get("motion_page", "motion.html")
        with ThreadPoolExecutor(max_workers=3) as pool:
            clips = list(pool.map(lambda i: motion_clip(i, page, lengths[i], scene_words[i], out_dir, args.force, scenes[i]),
                                  range(len(scenes))))
    else:
        # Every clip but the last runs XFADE longer so it can overlap the next scene.
        # Scenes with an animated shot in out_dir/<animation dir>/sceneNN.mp4 use it; the rest get camera moves.
        anim_dir = out_dir / spec["animation"] if spec.get("animation") else None

        def clip(i):
            shot = anim_dir / f"scene{i:02d}.mp4" if anim_dir else None
            if shot and shot.exists():
                return anim_clip(i, shot, lengths[i], width, height, out_dir, args.force)
            return ken_burns_clip(i, out_dir / f"scene{i:02d}.png", lengths[i], width, height, out_dir, args.force,
                                  scenes[i].get("fx"), circles[i])
        with ThreadPoolExecutor(max_workers=2) as pool:
            clips = list(pool.map(clip, range(len(scenes))))

    caption_words = scene_words
    if spec.get("cast"):
        narr = spec.get("caption_speakers", ["narrator"])
        caption_words = []
        for i, words in enumerate(scene_words):
            spans = [(a, b) for who, _, a, b in json.loads((out_dir / f"scene{i:02d}.lines.json").read_text()) if who in narr]
            caption_words.append([w for w in words if any(a - 0.05 <= w[1] <= b + 0.05 for a, b in spans)])
    captions = out_dir / "captions.ass"
    cap_style = spec.get("caption") or {}
    if cap_style.get("mode") == "boxes":
        blocks = None
        if cap_style.get("bubbles") and not motion and detect_faces(out_dir, len(scenes)):
            blocks = [bubble_blocks(out_dir / f"scene{i:02d}.faces.json", i, circles[i], width, height)
                      for i in range(len(scenes))]
        BUBBLE_WARNINGS.clear()
        write_boxes(scenes, [json.loads((out_dir / f"scene{i:02d}.lines.json").read_text()) for i in range(len(scenes))],
                    starts, durations, width, height, captions, style=cap_style,
                    narrators=spec.get("caption_speakers", ["narrator"]),
                    images=bubble_images, blocks=blocks)
        (out_dir / "bubble_warnings.txt").write_text("".join(w + "\n" for w in BUBBLE_WARNINGS))
        for w in BUBBLE_WARNINGS:
            print(f"  WARNING: {w}: redraw this panel with more empty space")
    else:
        write_captions(caption_words, starts, width, height, captions,
                       keywords=spec.get("keywords", []),
                       title=spec.get("title") if spec.get("title_card", True) else None,
                       style=spec.get("caption"))
    if args.captions_only:
        print(f"Captions written: {captions}")
        return
    final = out_dir / f"{name}.mp4"
    print("Assembling final video...")
    if spec.get("cast"):
        for i, sc in enumerate(scenes):
            sc["_line_times"] = [(l[2], l[3]) for l in json.loads((out_dir / f"scene{i:02d}.lines.json").read_text())]
    cues = sound_cues(scenes, scene_words, starts)
    fonts = cap_style.get("fonts_dir")
    assemble(clips, audios, durations, captions, final, cues=cues, music=spec.get("music"),
             fonts_dir=Path(__file__).parent / fonts if fonts else None)
    print(f"Done: {final} ({probe_duration(final):.1f}s)")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(f"ffmpeg failed:\n{e.stderr.decode()[-2000:]}")
    except requests.HTTPError as e:
        sys.exit(f"API error {e.response.status_code}: {e.response.text[:500]}")
