"""Write music.wav: a quiet synthesised chord loop, so there is no third-party track to license."""
import array, math, wave

RATE, BAR = 48000, 2.4
CHORDS = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]

out = array.array("h")
for chord in CHORDS:
    n = int(RATE * BAR)
    for i in range(n):
        t = i / RATE
        edge = min(1.0, t / 0.3, (BAR - t) / 0.3)
        pad = sum(math.sin(2 * math.pi * f * t) for f in chord) / 3
        step = int(t / 0.3)
        note = chord[(0, 1, 2, 1)[step % 4]] * 2
        u = t - step * 0.3
        pluck = math.sin(2 * math.pi * note * u) * math.exp(-u * 14) * min(1.0, u / 0.005)
        out.append(int(32767 * edge * (0.45 * pad + 0.4 * pluck)))

with wave.open("music.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(out.tobytes())
