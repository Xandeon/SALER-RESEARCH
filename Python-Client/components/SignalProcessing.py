
# Benjamin Waters | CSM SALER Research | 6/24/2024


import numpy as np
from scipy.signal import savgol_filter

# I wrote this a long time ago for bias scans. it is pretty redundant
def normalized_box_blur_smooth(data, rect_width=40, kernel_width=30):
    # Pre-calculate min and max
    data_min = np.min(data)
    data_max = np.max(data)

    # normalization to values between 0 and 1
    data_normal = (data - data_min) / (data_max - data_min)

    # Convolve with normalized rectangular filter (box blur)
    smooth_filter = np.ones(rect_width) / rect_width
    data_normal_smooth = np.convolve(smooth_filter, data_normal, mode='same')

    # Denormalize back to original amplitude
    smoothed_data = data_normal_smooth * (data_max - data_min) + data_min

    # Second order difference kernel
    kernel2 = np.concatenate((np.ones(kernel_width // 2), -2 * np.ones(1), np.ones(kernel_width // 2)))
    kernel2 /= np.sum(np.abs(kernel2))  # Normalize the kernel

    # Convolve the data with the second order difference kernel
    smoothed_data2 = np.convolve(smoothed_data, kernel2, mode='same')

    # Apply gain compensation, (preserve amplitudes)
    smoothed_data_max = np.max(smoothed_data)
    smooth_data_out_max = np.max(smoothed_data2)
    gain_factor = smoothed_data_max / smooth_data_out_max if smooth_data_out_max != 0 else 1
    smooth_data_out = smoothed_data2 * gain_factor

    return smooth_data_out

# https://en.wikipedia.org/wiki/Savitzky–Golay_filter
def savitzky_golay_smooth(data, window_length=11, poly_order=2):
    # window_length must be a positive odd number
    return savgol_filter(data, window_length, poly_order)

