import numpy as np


def zero_padding(entrance_signal, time_signal, length):
    """
    Extends a signal by appending zeros at the end (zero-padding).

    Zero-padding increases the number of points fed into the FFT, which
    interpolates the spectrum and improves frequency resolution display
    without adding new information to the signal.

    Parameters
    ----------
    entrance_signal : np.ndarray
        Original time-domain signal (1D array).
    time_signal : np.ndarray
        Time axis corresponding to entrance_signal.
        Used to extract the sampling interval delta_t.
    length : int
        Number of additional signal lengths to append as zeros.
        Example: length=1 doubles the signal size,
                 length=2 triples it.

    Returns
    -------
    output_signal : np.ndarray
        Zero-padded signal of length N = l * (1 + length).
    time_output : np.ndarray
        Extended time axis matching the new signal length,
        sampled at the same interval delta_t.
    """

    l = len(entrance_signal)

    # Extract the sampling interval from consecutive time samples
    delta_t = time_signal[1] - time_signal[0]

    # Compute the target length: original + (length) additional copies worth of zeros
    N = l + length * l

    # Build the zero-padding array to fill the gap between l and N
    zeros = np.zeros(N - l)

    # Concatenate the original signal with the zeros
    output_signal = np.concatenate([entrance_signal, zeros])

    # Rebuild a consistent time axis for the extended signal
    time_output = np.arange(N) * delta_t

 
    a = len(time_output) - len(output_signal)
    print("a =", a)   
    output_signal=np.array(output_signal)
    time_output=np.array(time_output)
    return output_signal, time_output


def hamming_window(entrance_signal):
    """
    Applies a Hamming window to a time-domain signal.

    Multiplying a signal by a Hamming window before computing the FFT
    reduces spectral leakage caused by the implicit rectangular window
    of a finite-length acquisition. The Hamming window tapers the signal
    smoothly to near-zero at both ends.

    The window coefficient at sample i is defined as:
        w(i) = 0.54 - 0.46 * cos(2 * pi * i / (L - 1))

    Parameters
    ----------
    entrance_signal : array-like
        Time-domain signal to be windowed (1D).

    Returns
    -------
    output : list
        Windowed signal of the same length as entrance_signal,
        with each sample weighted by its Hamming coefficient.
    """

    output = []
    L = len(entrance_signal)

    for i in range(L):
        # Compute the Hamming coefficient for this sample position
        w = 0.54 - 0.46 * np.cos(2 * np.pi * i / L)

        # Weight the signal sample by the window coefficient
        output.append(entrance_signal[i] * w)
    output=np.array(output)
    return output

def mean_upper_filter(V, pourcent_upper, margin):
    """
    Filters a FFT spectrum by zeroing out all frequency bins that do not
    belong to a significant peak.

    A peak is defined as a contiguous region where the spectrum amplitude
    exceeds (pourcent_upper * 100) times the local sliding mean. Each
    detected peak is represented by its central bin index, and a window of
    +/- margin bins around that center is preserved. Everything else is
    set to zero.

    Parameters
    ----------
    V : np.ndarray
        FFT amplitude spectrum (1D array).
    pourcent_upper : float
        Threshold multiplier. A bin is considered part of a peak when its
        amplitude exceeds pourcent_upper * 100 * local_mean.
        Example: 0.05 means the bin must be 5x above the local mean.
    margin : int
        Half-width (in bins) of the window preserved around each peak center.

    Returns
    -------
    V : np.ndarray
        Filtered spectrum with all non-peak bins set to zero.
    """

    # --- Initialisation ---
    mean = 0
    freq_list = []        # list of central bin indices of detected peaks
    mean_length = 10000   # sliding window size for local mean computation
    temp_list_freq = []   # temporary storage for [start, end] of current peak
    count = -1            # index pointer into temp_list_freq
    i_min_in = False      # True while we are inside a peak (above threshold)
    i_max_in = False      # True once a peak has been closed (below threshold)

    # --- Peak detection loop ---
    for i in range(len(V)):

        # Update the local sliding mean
        # For the first sample, the mean equals the sample itself
        if i == 0:
            mean = V[i] / (i + 1)

        # Cumulative mean while the window is not yet full
        if i < mean_length:
            mean = (mean * i + V[i]) / (i + 1)

        # Sliding window mean once enough samples are available:
        # add the new sample and drop the oldest one
        if i > mean_length:
            mean = (mean * mean_length + V[i] - V[i - mean_length]) / mean_length

        # --- Rising edge: bin crosses above the threshold ---
        # Record the start index of a new peak
        if V[i] > pourcent_upper * 100 * mean:
            if i_min_in == False:
                i_min_in = True
                i_max_in = False
                a = [i]          # a[0] = start bin of the peak

        # --- Falling edge: bin drops back below the threshold ---
        # Close the current peak, compute its center, and store it
        if V[i] < pourcent_upper * 100 * mean:
            if i_max_in == False:
                i_min_in = False
                i_max_in = True
                a.append(i - 1)           # a[1] = last bin of the peak
                temp_list_freq.append(a)
                count += 1

                b = temp_list_freq[count][0]   # peak start bin
                c = temp_list_freq[count][1]   # peak end bin

                # Compute the central bin index (rounded up if odd span)
                if (c - b) % 2 == 0:
                    f = (c + b) // 2
                else:
                    f = (c + b + 1) // 2
                freq_list.append(f)

    # --- Build the binary mask ---
    # All bins outside a +/- margin window around each peak center are zeroed
    mask = np.zeros(len(V), dtype=bool)
    for j in freq_list:
        lo = max(0, j - margin)
        hi = min(len(V), j + margin + 1)
        mask[int(lo):int(hi)] = True          # preserve this window

    # Apply the mask: zero out every bin not belonging to a detected peak
    V[~mask] = 0
    return V