import pandas as pd
import numpy as np
import sounddevice as sd
from scipy.signal import resample_poly
from math import gcd

data = pd.read_csv("data/filtered2_signal.csv", sep=None, engine="python")
time    = data.iloc[:, 0].values
voltage = data.iloc[:, 1].values

# Compute original sampling frequency from the time axis (in seconds)
delta_t = time[1] - time[0]
Fs_original = int(round(1.0 / delta_t))
print(f"Original Fs = {Fs_original} Hz")  # ~416667 Hz

# Target sampling frequency for audio playback
Fs_target = 44100  # Hz

# Resample: reduce from Fs_original to Fs_target
# resample_poly requires integer up/down ratios
g = gcd(Fs_target, Fs_original)
up   = Fs_target  // g
down = Fs_original // g
print(f"Resampling with up={up}, down={down}")

audio = resample_poly(voltage, up, down)

# Normalize to [-1, 1]
audio = audio / np.max(np.abs(audio))
audio = audio.astype(np.float32)

print(f"Playing {len(audio)/Fs_target:.2f} seconds of audio")

sd.play(audio, Fs_target)
sd.wait()