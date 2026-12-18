import os
import io
import math
import wave
import struct
import tempfile
import threading
import subprocess
import shutil

def _synth_and_play(segments, volume=0.24):
    def _worker():
        try:
            sr = 22050
            frames = bytearray()
            lfsr = 0x7FFF
            noise_bit = 1

            for f0, f1, dur, mode, vib in segments:
                n_samples = max(1, int(sr * dur))
                phase = 0.0
                for i in range(n_samples):
                    prog = i / float(n_samples)
                    env = max(0.0, 1.0 - (prog ** 1.3) * 0.85)
                    freq = f0 + (f1 - f0) * prog
                    if vib > 0:
                        freq += math.sin(2.0 * math.pi * vib * (i / float(sr))) * (freq * 0.05)

                    if mode == "noise":
                        step_mod = max(1, int(sr / max(200.0, freq * 2.0)))
                        if i % step_mod == 0:
                            bit = ((lfsr >> 0) ^ (lfsr >> 1)) & 1
                            lfsr = (lfsr >> 1) | (bit << 14)
                            noise_bit = 1 if (lfsr & 1) else -1
                        val = noise_bit * volume * env
                    elif mode == "pulse25":
                        phase = (phase + freq / sr) % 1.0
                        val = (1.0 if phase < 0.25 else -1.0) * volume * env
                    else:
                        phase = (phase + freq / sr) % 1.0
                        val = (4.0 * abs(phase - 0.5) - 1.0) * volume * env

                    frames.extend(struct.pack("<h", int(max(-32767, min(32767, val * 32767)))))

            buf = io.BytesIO()
            with wave.open(buf, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes(frames)

            if os.name == "nt":
                import winsound
                winsound.PlaySound(buf.getvalue(), winsound.SND_MEMORY)
            else:
                fd, path = tempfile.mkstemp(suffix=".wav")
                try:
                    os.fchmod(fd, 0o600)
                    os.write(fd, buf.getvalue())
                finally:
                    os.close(fd)
                try:
                    player = shutil.which("paplay") or shutil.which("aplay") or shutil.which("afplay")
                    if player:
                        subprocess.run([player, path], shell=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                finally:
                    if os.path.exists(path):
                        os.remove(path)
        except Exception:
            pass

    threading.Thread(target=_worker, daemon=True).start()

def play_bunny_squeak():
    _synth_and_play([
        (980, 1480, 0.06, "triangle", 18),
        (1320, 1760, 0.08, "triangle", 22),
    ], volume=0.22)

def play_binky():
    _synth_and_play([
        (660, 990, 0.06, "pulse25", 0),
        (990, 1320, 0.06, "pulse25", 0),
        (1320, 1760, 0.11, "pulse25", 16),
    ], volume=0.23)

def play_crunch():
    _synth_and_play([
        (1200, 500, 0.04, "noise", 0),
        (880, 1180, 0.04, "triangle", 0),
        (1400, 600, 0.05, "noise", 0),
    ], volume=0.22)

def play_dig():
    _synth_and_play([
        (420, 180, 0.06, "noise", 0),
        (360, 150, 0.07, "noise", 0),
    ], volume=0.22)

def play_water():
    _synth_and_play([
        (1100, 1650, 0.05, "triangle", 30),
        (1350, 1950, 0.07, "triangle", 35),
    ], volume=0.20)

def play_golden_carrot():
    _synth_and_play([
        (784, 784, 0.06, "pulse25", 0),
        (1046, 1046, 0.06, "pulse25", 0),
        (1318, 1318, 0.06, "pulse25", 0),
        (1568, 1568, 0.18, "pulse25", 14),
    ], volume=0.24)

def play_loaf_nap():
    _synth_and_play([
        (880, 880, 0.09, "triangle", 0),
        (784, 784, 0.09, "triangle", 0),
        (659, 659, 0.16, "triangle", 6),
    ], volume=0.22)

def play_bunny_thump():
    _synth_and_play([
        (260, 120, 0.08, "noise", 0),
        (310, 180, 0.11, "pulse25", 45),
    ], volume=0.25)
