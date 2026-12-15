"""Build the 12 local audition clips from the original SpeechKit WAVs using FFmpeg."""

import os
import shutil
import neighbor_voice
from pathlib import Path
import subprocess
import wave

ROOT = Path(__file__).resolve().parents[2] / "output/audio/meme-cast-v1"
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
FILTERS = [
    "anull",
    "asetrate=23600,aresample=22050",
    "anull",
    "asetrate=21000,aresample=22050",
    "anull",  # 05 · Approved garage take, original pitch and timing.
    "asetrate=23900,aresample=22050",
    "anull",
    "asetrate=23100,aresample=22050",
    "asetrate=19700,aresample=22050,equalizer=f=165:t=q:w=1:g=2",
    "asetrate=18500,aresample=22050,atempo=1.24,acrusher=bits=9:mix=0.12",
    "atrim=start=0.59,asetpts=PTS-STARTPTS,afade=in:st=0:d=0.025,asetrate=20700,aresample=22050",
    "asetrate=27300,aresample=22050,atempo=0.87,highpass=f=440,equalizer=f=1800:t=q:w=1.1:g=5,tremolo=f=31:d=0.32",
]

# Timings refer to the specific 06 and 11 takes in meme-cast-v1.
REPEAT = (
    "[0:a]asplit=2[st][whole];"
    "[st]atrim=start=0.125:end=0.205,asetpts=PTS-STARTPTS,"
    "afade=in:st=0:d=0.01,afade=out:st=0.06:d=0.02,apad=pad_dur=0.07[p];"
    "[whole]atrim=start=0.105,asetpts=PTS-STARTPTS,afade=in:st=0:d=0.01[r];"
    "[p][r]concat=n=2:v=0:a=1,"
)
PURR = (
    ",adelay=410:all=1[a];"
    "aevalsrc='(0.05*sin(2*PI*94*t)+0.042*sin(2*PI*141*t)+0.03*sin(2*PI*188*t)"
    "+0.018*sin(2*PI*282*t)+0.015*sin(2*PI*376*t))"
    "*(0.52+0.48*sin(2*PI*(22.5*t+1.6*t*t)))':s=22050:d=0.8,"
    "afade=in:st=0:d=0.12,afade=out:st=0.34:d=0.46[p];"
    "[a][p]amix=inputs=2:normalize=0"
)


def build(only=None):
    dest = ROOT / "preview"
    dest.mkdir(exist_ok=True)
    for n, chain in enumerate(FILTERS, 1):
        if only is not None and n != only:
            continue
        if n == 6:
            chain = REPEAT + chain
        if n == 11:
            chain = "[0:a]" + chain + PURR
        filename = f"{n:02}.wav"
        source = ROOT / filename
        if n == 1:
            approved = ROOT / "zhanna/approved-v3.wav"
            if approved.is_file():
                shutil.copyfile(approved, dest / filename)
                continue
            source = ROOT / "zhanna/v3.wav"
            chain = "highpass=f=70"
        if n == 3:
            source = ROOT / "03-strict-processed.wav"
            neighbor_voice.render(ROOT / "03-strict.wav", source)
        subprocess.run([
            FFMPEG, "-v", "error", "-y", "-i", source,
            "-filter_complex", chain + ",loudnorm=I=-17:TP=-1.5:LRA=8",
            "-ar", "24000", "-ac", "1", dest / filename,
        ], check=True)

    with wave.open(str(ROOT / "all.wav"), "wb") as reel:
        reel.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
        for n in range(1, len(FILTERS) + 1):
            with wave.open(str(dest / f"{n:02}.wav")) as sample:
                if n > 1:
                    reel.writeframes(bytes(12000))  # 250 ms
                reel.writeframes(sample.readframes(sample.getnframes()))


if __name__ == "__main__":
    build()
