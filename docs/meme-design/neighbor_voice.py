"""Actor 03. Lower the clean take uniformly, retaining its original contour."""
import os
import subprocess
import sys
import wave

SEMITONES = -1.55


def render(src, dest):
    with wave.open(str(src), "rb") as stream:
        if stream.getparams()[:3] != (1, 2, 22050):
            raise ValueError("Expected 22050 Hz, mono, 16-bit PCM")
    rate = round(22050 * 2 ** (SEMITONES / 12))
    subprocess.run([
        os.environ.get("FFMPEG", "ffmpeg"), "-v", "error", "-y", "-i", str(src),
        "-af", f"asetrate={rate},aresample=22050", str(dest),
    ], check=True)


if __name__ == "__main__":
    render(*sys.argv[1:3])
