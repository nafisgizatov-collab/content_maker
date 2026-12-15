"""№ 16. Lower register based on the measured median of voice 15 v3. Times refer to the dry WAV."""
import argparse
import os
from pathlib import Path
import subprocess

import numpy as np
import parselmouth as pm
from parselmouth.praat import call

ROOT = Path(__file__).resolve().parents[2] / "output/audio/meme-cast-v1"


def render(source, dest, cracks, onset):
    s = pm.Sound(str(source))
    p = s.to_pitch(.005, 95, 440)
    m = call(s, "To Manipulation", .005, 95, 440)
    tier = call(m, "Extract pitch tier")
    call(tier, "Remove points between", 0, s.duration)
    rng = np.random.default_rng(16)
    t = s.xs()

    def noise(n):
        a = np.arange(0, s.duration + 1, 1/n)
        return np.interp(t, a, rng.normal(size=len(a)))

    def pulse(c, w):
        return np.exp(-.5 * ((t-c)/w)**2)

    wobble = np.sin(np.cumsum(2*np.pi*(5.6+noise(4)*1.1))/s.sampling_frequency)
    bend = 1+.063*wobble+.014*noise(17)+.019*noise(160)+.085*pulse(onset+.22,.20)
    gain = 1+.07*wobble+.045*noise(37)
    for i, c in enumerate(cracks):
        h = (.28,.36,.23,.57,.63)[i%5]
        bend += h*pulse(c-.042,.031)-.31*pulse(c+.017,.033)
        gain -= .82*pulse(c,.024)+.19*pulse(c+.04,.03)
    f0 = p.selected_array["frequency"]
    x, f = p.xs()[f0>0], f0[f0>0]
    if not len(f):
        raise ValueError("No voiced frames")
    base = 148 * 2**(-1.5/12)
    freq = np.clip(base*(f/np.median(f))**.82*np.interp(x,t,bend),88,315)
    for a,b in zip(x,freq):
        call(tier, "Add point", a, b)
    call([tier,m], "Replace pitch tier")
    y = call(m, "Get resynthesis (overlap-add)").values[0]
    v = np.interp(t,p.xs(),(f0>0).astype(float))
    phase = np.cumsum(np.interp(t,x,freq))*np.pi/s.sampling_frequency
    rough = .27+sum(.37*pulse(c,.092) for c in cracks)
    y *= gain*(1+rough*v*np.sin(phase))
    y /= max(abs(y))*1.12
    dest.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run([os.environ.get("FFMPEG","ffmpeg"),"-v","error","-y","-f","f32le",
                    "-ar",str(round(s.sampling_frequency*22400/22050)),"-ac","1","-i","pipe:0","-af",
                    "aresample=24000,highpass=f=82,equalizer=f=900:t=q:w=1:g=2,atempo=0.94,loudnorm=I=-17:TP=-1.5:LRA=8",
                    "-ar","24000",str(dest)],input=y.astype("<f4").tobytes(),check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source",type=Path,default=ROOT/"16.wav")
    parser.add_argument("--dest",type=Path,default=ROOT/"preview/16.wav")
    parser.add_argument("--cracks",type=float,nargs="*",default=[.63,1.43,2.48])
    parser.add_argument("--onset",type=float,default=1.90)
    args = parser.parse_args()
    render(args.source,args.dest,args.cracks,args.onset)
