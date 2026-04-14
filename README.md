 Big Muff Guitar Pedal — Personal Project

A personal hobby project exploring the electronics and signal processing behind the iconic Big Muff Pi fuzz/distortion guitar pedal. This project is entirely independent — not part of any academic curriculum or professional work.


Project Goals
The Big Muff Pi is one of the most iconic guitar effect pedals in rock history, known for its thick, sustain-heavy distortion. The goal of this project was to understand it and recreat it from an electronics and signal processing perspective, by:
Analyzing the frequency response of the circuit
Attempting a circuit simulation in LTspice
Writing Python tools to process and filter real audio signals captured from the circuit


 What Was Done
1. Frequency Analysis
A real signal was captured from an electric guitare with an oscilloscope (exported as .csv). The signal was then analyzed using FFT to study its frequency content.
The processing pipeline (noise-filtration.py) applies:

Hamming windowing — reduces spectral leakage before FFT
Zero-padding — interpolates the spectrum for better frequency resolution
Peak-based filtering (mean_upper_filter) — isolates significant frequency components by comparing bins against a local sliding mean, zeroing out everything that isn't a clear peak
Audio band limiting — keeps only frequencies between 20 Hz and 20 kHz
Inverse FFT — reconstructs the filtered time-domain signal

The simulation of the circuit was made with LTspice.

2. Audio Playback
audio.py resamples the filtered signal from its original high sampling rate (~416 kHz) down to 44.1 kHz using polyphase resampling (scipy.signal.resample_poly), then plays it back as audio via sounddevice. This allows you to actually hear the processed signal.
4. LTspice Simulation — Did Not Work
An attempt was made to simulate the Big Muff circuit in LTspice to study its frequency response theoretically. Unfortunately, this part of the project was not successful — the simulation produced unusable results, likely due to issues with component models or incorrect netlist configuration. This remains an open problem.




