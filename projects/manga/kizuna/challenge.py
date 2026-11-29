"""The "try not to cry" challenge cut of KIZUNA episode 1, made from the rendered video.

  python3 projects/manga/kizuna/challenge.py

Puts Hana's dare in front of the video (her pointing panel, scene 228, with a "TRY NOT TO CRY" card and a bubble; her
line is voiced with ElevenLabs if promo/../challenge/intro_voice.wav is missing), then shows a small silent "TEAR CHECK"
badge in the top-right corner at the saddest moments. Hana's closing line (scene 228 in build.py) asks how it went.
Output: output/manga/kizuna/kizuna_1080p_upload.mp4 (CRF 22). It prints the intro length, which shifts every chapter.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "output" / "manga" / "kizuna"
WORK = OUT / "challenge"
sys.path.insert(0, str(ROOT / "tools"))
W, H = 1920, 1080
XF = 0.5  # crossfade from the dare into the story
HOST_VOICE = "vGQNBgLaiM3EdZtxIiuY"  # Aerisita, Hana's voice
DARE = ("[excited] Hiii, it's Hana! Today I have a challenge for you. Can you finish this whole story... without a "
        "single tear? [playful] If you cry, comment the exact moment you broke! Ready? Let's go!")
# (scene, why): the badge shows 0.8 s into the scene for 4 s
CHECKS = [(38, "the drawing, 'it was the onions'"), (43, "the run to the hospital in the rain"),
          (101, "his letter, 'you were never a burden'"), (207, "happy birthday, alone, with one cake"),
          (218, "his note, 'please don't tell my sister'")]


def run(*cmd):
    subprocess.run([str(c) for c in cmd], check=True)


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                capture_output=True, text=True, check=True).stdout)


def dare_card(path):
    """Transparent 1920x1080 layer: the challenge card top-left, Hana's question in a pink bubble on the right."""
    from PIL import Image
    from comic_thumb import bubble, label
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    label(img, "TRY NOT TO CRY", 720, 70, size=76)
    label(img, "CHALLENGE", 560, 200, size=50)
    bubble(img, "Can you finish this story without a single tear?", "f", 1575, 720, size=56, width=15)
    img.save(path)


def badge(path):
    """The "tear check" badge: a white box with a black border, a blue tear, red words."""
    from PIL import Image, ImageDraw, ImageFont
    f1 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf", 46)
    f2 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf", 30)
    img = Image.new("RGBA", (500, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((4, 4, 496, 146), 18, fill=(255, 255, 255), outline=(0, 0, 0), width=5)
    # a tear: a circle with a point on top
    cx, cy, r = 70, 88, 30
    d.polygon([(cx, cy - r - 34), (cx - r + 3, cy - 10), (cx + r - 3, cy - 10)], fill=(40, 140, 255), outline=(0, 0, 0))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 140, 255), outline=(0, 0, 0), width=3)
    d.ellipse((cx - 14, cy - 12, cx - 4, cy + 2), fill=(255, 255, 255))
    d.text((122, 22), "TEAR CHECK", font=f1, fill=(225, 20, 30))
    d.text((124, 84), "STILL HOLDING ON?", font=f2, fill=(20, 20, 20))
    img.save(path)


def dare_voice(path):
    code = ("import sys, soundfile as sf; sys.path.insert(0, '.'); import make_video as mv; "
            f"a, sr = mv.eleven_v3_line({DARE!r}, {HOST_VOICE!r}); sf.write({str(path)!r}, a, sr)")
    run("uv", "run", "--extra", "local-audio", "python", "-c", code)


def main():
    WORK.mkdir(exist_ok=True)
    spec = json.loads((HERE / "script.json").read_text())
    pad = spec.get("scene_pad", 0.7)
    durs = [duration(OUT / f"scene{i:02d}.mp3") + pad for i in range(len(spec["scenes"]))]
    starts = [sum(durs[:i]) for i in range(len(durs))]
    voice = WORK / "intro_voice.wav"
    if not voice.exists():
        dare_voice(voice)
    dare_card(WORK / "dare.png")
    badge(WORK / "badge.png")
    intro = WORK / "intro.mp4"
    t = duration(voice) + 1.3
    # Hana's panel with a slow push-in, the card fading in; her voice loudness-matched to the video (-14 LUFS)
    run("ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", f"{t:.3f}", "-i", OUT / "scene228.png",
        "-loop", "1", "-framerate", "30", "-t", f"{t:.3f}", "-i", WORK / "dare.png", "-i", voice, "-filter_complex",
        f"[0:v]zoompan=z='1+0.0005*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30[bg];"
        "[1:v]format=rgba,fade=in:st=0.2:d=0.4:alpha=1[card];[bg][card]overlay=0:0,format=yuv420p[v];"
        f"[2:a]adelay=350|350,apad,atrim=0:{t:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100,"
        "aformat=channel_layouts=stereo[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-c:a", "aac", "-b:a", "192k",
        "-t", f"{t:.3f}", intro)
    t = duration(intro)
    shift = t - XF
    # the badges: one looping picture, faded in and out at each check, over the crossfaded video
    chain, prev = [], "[vx]"
    inputs = []
    for n, (scene, _) in enumerate(CHECKS):
        a = starts[scene] + shift + 0.8
        inputs += ["-loop", "1", "-framerate", "30", "-t", f"{a + 4.4:.3f}", "-i", WORK / "badge.png"]
        chain.append(f"[{2 + n}:v]format=rgba,fade=in:st={a:.3f}:d=0.3:alpha=1,fade=out:st={a + 3.7:.3f}:d=0.3:alpha=1[b{n}]")
        chain.append(f"{prev}[b{n}]overlay=W-w-40:40:eof_action=pass[o{n}]")
        prev = f"[o{n}]"
    final = OUT / "kizuna_1080p_upload.mp4"
    run("ffmpeg", "-v", "error", "-y", "-i", intro, "-i", OUT / "kizuna.mp4", *inputs, "-filter_complex",
        f"[0:v]settb=1/30,fps=30[i];[1:v]settb=1/30,fps=30[m];[i][m]xfade=transition=fade:duration={XF}:offset={shift:.3f}[vx];"
        f"[0:a][1:a]acrossfade=d={XF}[a];" + ";".join(chain) + f";{prev}format=yuv420p[v]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", final)
    print(f"intro {t:.2f}s, story shifted by {shift:.2f}s; badges at "
          + ", ".join(f"{(starts[s] + shift + 0.8) // 60:.0f}:{(starts[s] + shift + 0.8) % 60:04.1f}" for s, _ in CHECKS))
    print(f"{final} ({duration(final):.1f}s)")


if __name__ == "__main__":
    main()
