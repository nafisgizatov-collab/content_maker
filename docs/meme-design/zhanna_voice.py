"""Жанна, проба 2. Время акцентов задано в секундах чистой записи 01."""
from pathlib import Path
import numpy as np
import parselmouth as pm
from parselmouth.praat import call

ROOT = Path(__file__).resolve().parents[2] / "output/audio/meme-cast-v1/zhanna"
SOURCE = ROOT / "julia-b2b6c2758757845246c9.wav"


def render():
    s = pm.Sound(str(SOURCE))
    sr = int(s.sampling_frequency)
    pitch = s.to_pitch(.005, 110, 460)
    m = call(s, "To Manipulation", .005, 110, 460)
    tier = call(m, "Extract pitch tier")
    call(tier, "Remove points between", 0, s.duration)
    # Тембр кадровички, приподнятая бровь на «ой», заговорщическое «я сама».
    def bell(t, center, width):
        return np.exp(-.5*((t-center)/width)**2)

    for t, f in zip(pitch.xs(), pitch.selected_array['frequency']):
        if f == 0:
            continue
        semitones = (-1.20 + 1.65*bell(t,.94,.085) - .8*bell(t,1.58,.11)
                     + 4.4*bell(t,2.115,.046) - 1.6*bell(t,2.225,.05)
                     - .9*bell(t,2.64,.085) + 1.1*bell(t,3.28,.095)
                     - 1.3*bell(t,4.14,.085) + 2.4*bell(t,4.43,.081)
                     - 1.5*bell(t,4.81,.16) - 1.1*bell(t,5.75,.21))
        call(tier, "Add point", t, f*2**(semitones/12))
    call([tier,m], "Replace pitch tier")
    sound = call(m, "Get resynthesis (overlap-add)")
    t = sound.xs()
    gain = (1 + .21*bell(t,.94,.09) - .14*bell(t,2.12,.11)
            + .12*bell(t,3.31,.1) + .20*bell(t,4.42,.09)
            - .28*np.clip((t-4.50)/.26,0,1))
    y = sound.values[0]*gain
    # Склеиваем только на участках тишины, слегка смягчая края.
    def part(a, b):
        z = y[round(sr*a):round(sr*b)].copy()
        n = round(.007*sr)
        z[:n] *= np.linspace(0,1,n)
        z[-n:] *= np.linspace(1,0,n)
        return z

    def stretch(a, b, points):
        raw = pm.Sound(part(a,b),sr)
        manipulation = call(raw, "To Manipulation", .005, 96, 460)
        duration = call(manipulation, "Extract duration tier")
        for sec, ratio in points:
            call(duration, "Add point", sec-a, ratio)
        call([duration,manipulation],"Replace duration tier")
        return call(manipulation,"Get resynthesis (overlap-add)").values[0]

    intro = stretch(.098,1.83,[(.20,1),(.67,.96),(.91,1.18),(1.19,1),(1.65,1.02)])
    surprise = stretch(1.96,2.33,[(2.04,1),(2.10,1.50),(2.19,1.53),(2.28,1)])
    question = stretch(2.493,3.87,[(2.54,.99),(2.89,.94),(3.20,1.02),(3.38,1.13),(3.73,1)])
    confidence = stretch(3.88,6.12,[(4.09,.98),(4.31,1.03),(4.42,1.32),
                                    (4.60,1.05),(4.83,1),(5.16,1.16),(5.41,1.05),(5.96,.97)])
    result = np.concatenate([intro,surprise,question,confidence])
    pm.Sound(.87*result/np.max(np.abs(result)),sr).save(str(ROOT/"v2.wav"),'WAV')


if __name__ == '__main__':
    render()
