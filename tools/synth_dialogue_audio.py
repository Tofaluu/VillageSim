"""Generate the dialogue sound source WAVs in Saved/DialogueAudio."""
from array import array
import math
from pathlib import Path
import sys
import wave


RATE = 22050
SOUNDS = {
    "TextBlip": (0.032, 690, 510, 1),
    "Grunt": (0.145, 175, 105, 1),
    "Chuckle": (0.245, 245, 165, 3),
    "Sigh": (0.235, 290, 115, 1),
    "Gasp": (0.115, 220, 470, 1),
}


def synthesize(duration, start, end, pulses):
    phase = 0.0
    pcm = array("h")
    for frame in range(round(duration * RATE)):
        t = frame / RATE
        fraction = t / duration
        phase += math.tau * (start + (end - start) * fraction) / RATE
        envelope = min(1.0, t / 0.008) * (1.0 - fraction) ** 1.5
        pulse = math.sin(math.pi * ((fraction * pulses) % 1.0)) ** 1.4
        retro = math.sin(phase) + 0.28 * math.sin(3 * phase) + 0.08 * math.sin(5 * phase)
        pcm.append(round(15000 * envelope * pulse * retro))
    if sys.byteorder != "little":
        pcm.byteswap()
    return pcm.tobytes()


def main():
    output = Path(__file__).resolve().parents[1] / "Saved" / "DialogueAudio"
    output.mkdir(parents=True, exist_ok=True)
    for name, settings in SOUNDS.items():
        with wave.open(str(output / f"{name}.wav"), "wb") as sound:
            sound.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            sound.writeframes(synthesize(*settings))


if __name__ == "__main__":
    main()
