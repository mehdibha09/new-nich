"""Narration (Kokoro TTS), caption timing (faster-whisper), and original music + SFX synthesised with numpy."""
import difflib
import os
import re

import numpy as np
import soundfile as sf

SR = 48000
MODELS = os.environ.get("MODELS_DIR", "/tmp/models")
LEAD_IN = 0.12


def _resample(x, src, dst=SR):
    n = int(round(len(x) * dst / src))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def narrate(episode):
    """Return (voice track, scene timings, caption list)."""
    from faster_whisper import WhisperModel
    from kokoro_onnx import Kokoro

    tts = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")
    asr = WhisperModel("base.en", device="cpu", compute_type="int8")
    parts, scenes, captions = [np.zeros(int(LEAD_IN * SR), np.float32)], [], []
    t = LEAD_IN
    for i, scene in enumerate(episode["scenes"]):
        text = " ".join(c[1] for c in scene["chunks"])
        wav, sr = tts.create(text, voice=episode["voice"], speed=episode["speed"], lang="en-us")
        wav = _resample(wav, sr)
        # trim silence at both ends
        loud = np.where(np.abs(wav) > 0.01)[0]
        wav = wav[max(0, loud[0] - 960): loud[-1] + 2400]
        dur = len(wav) / SR

        # word timestamps -> a time for every character heard
        segs, _ = asr.transcribe(_resample(wav, SR, 16000), word_timestamps=True, language="en", condition_on_previous_text=False)
        segs = list(segs)
        transcript = "".join(s.text for s in segs).strip()
        heard, times = "", []
        for s in segs:
            for w in s.words:
                n = _norm(w.word)
                for k in range(len(n)):
                    times.append(w.start + (w.end - w.start) * k / len(n))
                heard += n
        said = "".join(_norm(c[1]) for c in scene["chunks"])
        at = [None] * len(said)
        for a, b, size in difflib.SequenceMatcher(None, said, heard, autojunk=False).get_matching_blocks():
            for k in range(size):
                at[a + k] = times[b + k]
        known = [k for k, v in enumerate(at) if v is not None]
        at = np.interp(np.arange(len(said)), known, [at[k] for k in known]) if known else np.linspace(0, dur, len(said))

        pos, starts = 0, []
        for chunk in scene["chunks"]:
            starts.append(t + float(at[min(pos, len(said) - 1)]))
            pos += len(_norm(chunk[1]))
        starts[0] = 0.0 if i == 0 else t
        ends = starts[1:] + [t + dur + scene["pause"] * 0.8]
        for (shown, _), a, b in zip(scene["chunks"], starts, ends):
            captions.append({"text": shown, "start": a, "end": b, "scene": i})
        end = t + dur + scene["pause"]
        scenes.append({"visual": scene["visual"], "start": 0 if i == 0 else t, "end": end, "cues": [max(0.0, s - t) for s in starts]})
        parts += [wav, np.zeros(int(scene["pause"] * SR), np.float32)]
        t = end
        print(f"  scene {i:2d} {scene['visual']:12s} {dur:5.2f}s  heard: {transcript}")
    return np.concatenate(parts), scenes, captions


# ---------- original music and sound effects (no samples, no third-party rights) ----------

def _env(n, attack, release):
    e = np.ones(n, np.float32)
    a, r = min(n, int(attack * SR)), min(n, int(release * SR))
    if a:
        e[:a] *= np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def _tone(freq, dur, harmonics=(1.0,), detune=0.0):
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for k, amp in enumerate(harmonics, 1):
        out += amp * np.sin(2 * np.pi * freq * k * t)
        if detune:
            out += amp * np.sin(2 * np.pi * freq * k * (1 + detune) * t + k)
    return (out / (sum(harmonics) * (2 if detune else 1))).astype(np.float32)


def _add(mix, sig, at, gain=1.0):
    i = int(at * SR)
    if i >= len(mix):
        return
    j = min(len(mix), i + len(sig))
    mix[i:j] += sig[: j - i] * gain


def music(total, scenes):
    """Dark A-minor pad and pulse that turns to C major when Voyager answers."""
    mix = np.zeros(int(total * SR) + SR, np.float32)
    minor = [[110, 130.81, 164.81], [87.31, 130.81, 174.61], [73.42, 110, 146.83], [82.41, 123.47, 164.81]]
    major = [[130.81, 164.81, 196], [98, 146.83, 196], [87.31, 130.81, 174.61], [130.81, 196, 261.63]]
    bar, t, i = 4.0, 0.0, 0
    while t < total:
        # major only while Voyager is healthy again: from an "answer" until the next failure
        mood = [s["visual"] for s in scenes if s["start"] <= t + 1 and s["visual"] in ("answer", "drop", "carrier")]
        chord = (major if mood and mood[-1] == "answer" else minor)[i % 4]
        for f in chord:
            _add(mix, _tone(f, bar + 1, (1, .35, .15), .004) * _env(int((bar + 1) * SR), 1.0, 1.2), t, .16)
        _add(mix, _tone(chord[0] / 2, bar, (1, .2)) * _env(int(bar * SR), .2, .8), t, .22)
        i += 1
        t += bar
    # heartbeat-style pulse, denser after the dead chip is revealed
    dense = next((s["start"] for s in scenes if s["visual"] in ("relocate", "records")), total / 2)
    t, k = 0.0, 0
    while t < total:
        step = .25 if dense <= t else .5
        note = [440, 523.25, 659.25, 523.25][k % 4]
        _add(mix, _tone(note, .18, (1, .25)) * _env(int(.18 * SR), .005, .17), t, .075 if k % 4 == 0 else .045)
        t += step
        k += 1
    # the music cuts out for the "it happened again" turn
    for s in scenes:
        if s["visual"] == "drop":
            a, b = int(s["start"] * SR), int(s["end"] * SR)
            mix[a:b] *= .12
    return mix[: int(total * SR)]


def sfx(total, scenes):
    mix = np.zeros(int(total * SR) + 2 * SR, np.float32)
    rng = np.random.default_rng(7)

    def whoosh(at):
        n = int(.45 * SR)
        noise = rng.standard_normal(n).astype(np.float32)
        noise = np.convolve(noise, np.ones(24) / 24, "same").astype(np.float32)
        _add(mix, noise * np.sin(np.linspace(0, np.pi, n)).astype(np.float32) ** 3, at - .25, .5)

    def boom(at, g=.8):
        t = np.arange(int(1.2 * SR)) / SR
        f = 38 + 60 * np.exp(-t * 9)
        _add(mix, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)).astype(np.float32), at, g)

    def blip(at, f=1400, g=.2, d=.07):
        _add(mix, _tone(f, d) * _env(int(d * SR), .004, d * .8), at, g)

    for s in scenes:
        v, a, c = s["visual"], s["start"], s["cues"]
        if a > 0:
            whoosh(a)
        if v == "hook":
            boom(0.02, .9)
            boom(a + c[-1], .6)
        if v == "gibberish":
            for k in range(14):
                blip(a + .1 + k * .11, int(rng.integers(500, 2400)), .09, .05)
        if v == "poke":
            blip(a + c[2], 880, .35, .25)
        if v == "deadchip":
            boom(a + c[0], .9)
        if v == "nospare":
            boom(a + c[-1], .5)
        if v == "relocate":
            for k in range(6):
                blip(a + .8 + k * .55, 700 + 110 * k, .16)
        if v == "nosim":
            blip(a + c[0], 220, .4, .22)
            blip(a + c[1], 220, .4, .22)
            blip(a + c[3], 990, .3, .2)
        if v == "signal":
            for k in range(int((s["end"] - a) / .5)):
                blip(a + k * .5, 1800, .07, .03)
        if v == "answer":
            boom(a, .5)
            for k, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
                blip(a + c[1] + k * .09, f, .28, .6)
        if v == "instruments":
            for k in range(4):
                blip(a + .35 + k * .4, 880 + 110 * k, .22, .14)
        if v == "silent_hook":
            boom(0.02, .9)
            boom(a + c[4], .6)
        if v == "drop":
            boom(a, .9)
        if v == "carrier":
            boom(a + c[1], .8)
        if v == "vectors":
            boom(a + c[-1], .5)
        if v == "back":
            boom(a, .5)
            for k, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
                blip(a + c[min(2, len(c) - 1)] + k * .09, f, .28, .6)
        if v == "lightday":
            boom(a + c[2], .7)
    return mix[: int(total * SR)]


def mix_master(voice, scenes, out_wav):
    total = len(voice) / SR
    voice = voice / (np.abs(voice).max() + 1e-9) * .85
    m, fx = (np.pad(x, (0, max(0, len(voice) - len(x))))[: len(voice)] for x in (music(total, scenes), sfx(total, scenes)))
    # duck the music under speech
    win = int(.25 * SR)
    c = np.concatenate([[0.0], np.cumsum(np.pad(np.abs(voice), (win // 2, win - win // 2)), dtype=np.float64)])
    energy = ((c[win:] - c[:-win]) / win)[: len(voice)]
    duck = 1 - .55 * np.clip(energy / .05, 0, 1)
    fade = _env(len(voice), .05, 1.2)
    out = voice + (m * duck * .17 + fx * .13) * fade
    # how far the voice sits above the music + effects bed while someone is speaking
    speaking = energy > .03
    bed = out - voice
    ratio = 20 * np.log10(np.sqrt(np.mean(voice[speaking] ** 2)) / (np.sqrt(np.mean(bed[speaking] ** 2)) + 1e-9))
    out = np.tanh(out * 1.05) * .95
    sf.write(out_wav, np.stack([out, out], 1), SR)
    return float(ratio)
