# Benjamin Waters | SALER Research | February 2024
# Plots all traces on same axis for a diagnostic view

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys


def clean_data(data, rect_width=40, kernel_width=30):

    # normalization to values between 0 and 1
    data_normal = (data - np.min(data)) / (np.max(data) - np.min(data))

    # Convolve with normalized rectangular filter
    smooth_filter = np.ones(rect_width) / rect_width
    data_normal_smooth = np.convolve(smooth_filter, data_normal, mode='same')

    # Denormalize back to original amplitude
    smoothed_data = data_normal_smooth * (np.max(data) - np.min(data)) + np.min(data)

    # second order difference kernel
    # Create a wide  second-order difference kernel
    kernel2 = np.concatenate((np.ones(kernel_width // 2), -2 * np.ones(1), np.ones(kernel_width // 2)))
    kernel2 /= np.sum(np.abs(kernel2))  # Normalize the kernel to ensure that its sum is zero

    # convolve the data with the second order difference kernel
    smoothed_data2 = np.convolve(smoothed_data, kernel2, mode='same')

    # apply gain compensation, (preserve amplitudes)
    gain_factor = np.max(smoothed_data) / np.max(smoothed_data2)
    smooth_data_out = smoothed_data2 * gain_factor

    return smooth_data_out


if len(sys.argv) != 2:
    print("Usage: python TracesWithScaling.py <data_file>")
    sys.exit(1)

data_file = sys.argv[1]

try:
    metadata_length = 7
    metadata = pd.read_csv(data_file, nrows=metadata_length-1)
    data = pd.read_csv(data_file, skiprows=metadata_length)
    traces = np.array([data[column].values for column in data.columns])

    fig, axs = plt.subplots(2, 1, figsize=(8, 6))

    for trace in traces:
        x_values = np.arange(len(trace))
        axs[0].plot(x_values, trace, linewidth=0.5)
        axs[1].plot(x_values[30:-30], clean_data(trace)[30:-30], linewidth=0.5)

    axs[0].set_title("Simultaneous Trace Run Raw")
    axs[0].set_ylabel("ADC Counts")

    axs[1].set_title("Smoothed Traces")
    axs[1].set_ylabel("ADC Counts")
    axs[1].set_xlabel("Unscaled Time")

    
    plt.tight_layout()
    plt.show()



except FileNotFoundError:
    print(f"Error: File '{data_file}' not found.")
    sys.exit(1)
except ValueError:
    print("Error: Invalid data format in the file.")
    sys.exit(1)
