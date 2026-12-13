"""Local processing for actor 03. Input is a clean SpeechKit 22050 Hz mono WAV."""
import array
import math
import os
import random
import subprocess
import sys
import wave
from pathlib import Path


def texture(src, dest, amount=1.0):
    with wave.open(str(src), "rb") as stream:
        if stream.getparams()[:3] != (1, 2, 22050):
            raise ValueError("Expected 22050 Hz, mono, 16-bit PCM")
        samples = array.array("h", stream.readframes(stream.getnframes()))
    rng = random.Random(304)
    result = array.array("h")
    env = jitter = drift = pulse = hiss = 0.
    for i, raw in enumerate(samples):
        env += .009 * (abs(raw)/32768 - env)
        if i % 76 == 0:
            drift = rng.uniform(-5.,5.)
        jitter += .039 * (drift-jitter)
        pulse += math.tau*(95+drift*4+10*math.sin(0.002*i))/22050
        weight = amount * min(1., env*18)
        t = min(len(samples)-1.001, max(0., i + weight*jitter))
        j = int(t)
        x = (samples[j] + (t-j)*(samples[j+1]-samples[j]))/32768
        hiss += .43*(rng.uniform(-1,1)-hiss)
        y = x*(1+weight*(.30*math.sin(pulse)+.10*math.sin(pulse*1.63)))
        y += weight*.26*hiss*env
        result.append(round(27000*math.tanh(y*1.55)))
    with wave.open(str(dest),"wb") as w:
        w.setparams((1,2,22050,0,'NONE',''))
        w.writeframes(result.tobytes())


def render(src, dest, rate=17300, amount=1.32, tempo=1.29, cat=False):
    import tempfile
    with tempfile.TemporaryDirectory() as work:
        textured = Path(work)/'texture.wav'
        texture(src,textured,amount)
        filters=(f"asetrate={rate},aresample=22050,atempo={tempo},highpass=f=82,"
                 "equalizer=f=175:t=q:w=1:g=2.2,equalizer=f=3400:t=q:w=1:g=2,"
                 "acompressor=threshold=0.16:ratio=2:attack=6:release=70")
        if cat:
            # Only for the original question take. Hold the vowel in «кот».
            filters = ("asplit=3[a][b][c];"
                       "[a]atrim=end=0.35,asetpts=PTS-STARTPTS[x];"
                       "[b]atrim=start=0.35:end=0.55,asetpts=PTS-STARTPTS,atempo=0.75,volume=1.23[y];"
                       "[c]atrim=start=0.55,asetpts=PTS-STARTPTS[z];"
                       "[x][y][z]concat=n=3:v=0:a=1," + filters)
        subprocess.run([os.environ.get('FFMPEG','ffmpeg'),'-v','error','-y','-i',str(textured),
                        '-filter_complex',filters,'-ar','22050',str(dest)],check=True)


if __name__ == '__main__':
    render(*sys.argv[1:3])
