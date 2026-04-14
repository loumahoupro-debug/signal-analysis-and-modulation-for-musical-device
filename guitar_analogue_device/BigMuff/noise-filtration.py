import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.fft import fft, fftfreq, ifft
import Filtre_functions as Filtre
# ----------------------------------------------------------------------------------
# Load oscilloscope data
# ----------------------------------------------------------------------------------
l=1219695
data = pd.read_csv("data/WFM07.csv")

time = data.iloc[:, 0].to_numpy()           # time column
voltage = data.iloc[:, 1].to_numpy()   # voltage column

# Number of sample points



# Sampling rate
Fs = 1 / (time[1] - time[0])     # sampling frequency (Hz)
Ts = 1 / Fs                      # sampling period (s)

print("Fs =", Fs, "Hz")
print("Ts =", Ts, "s")

# Time axis reconstruction



# ----------------------------------------------------------------------------------
# FFT filtering
# ----------------------------------------------------------------------------------


print(type(voltage))
voltage=Filtre.hamming_window(voltage)
voltage,time=Filtre.zero_padding(voltage,time,10)
V = fft(voltage)
N=len(voltage)
# Frequency axis (contains positive and negative frequencies)
complete_freq = fftfreq(N, Ts)

# Positive frequencies (for plotting)
freq = complete_freq[:N // 2]

# Filter limits
Fmax = 20000      # maximum frequency (Hz)
Fmin = 20         # minimum frequency (Hz)

V_filtered = V.copy()


print(type(V_filtered))
V_filtered=Filtre.mean_upper_filter(V_filtered,5,10)


# Remove frequencies outside the audio band
V_filtered[np.abs(complete_freq) > Fmax] = 0
V_filtered[np.abs(complete_freq) < Fmin] = 0

# Reconstruct filtered signal
voltage_filtered = ifft(V_filtered)


# ----------------------------------------------------------------------------------
# Display results
# ----------------------------------------------------------------------------------

def display():

    # Original signal
    plt.figure()
    plt.plot(time, voltage)
    plt.xlabel("Time (s)")
    plt.ylabel("Voltage (V)")
    plt.title("Original Signal")

    # FFT of the original signal
    plt.figure()
    plt.plot(freq, np.abs(V[:N // 2]))
    plt.xscale("log")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Amplitude (V)")
    plt.title("FFT Spectrum")

    # FFT after filtering
    plt.figure()
    plt.plot(freq, np.abs(V_filtered[:N // 2]))
    plt.xscale("log")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Amplitude (V)")
    plt.title("Filtered FFT Spectrum")

    # Filtered signal
    plt.figure()
    plt.plot(time, np.real(voltage_filtered))
    plt.xlabel("Time (s)")
    plt.ylabel("Voltage (V)")
    plt.title("Filtered Signal")

    plt.show()


display()


# ----------------------------------------------------------------------------------
# Save filtered signal to CSV (for LTspice or further processing)
# ----------------------------------------------------------------------------------

def save():

    df = pd.DataFrame({
        "Time (s)": time,
        "Voltage (V)": np.real(voltage_filtered),
        
    })

    df.to_csv("data/filtered2_signal.csv", index=False, header=False)


save()

