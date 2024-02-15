# Benjamin Waters | SALER Research | February 2024
# Plots all traces on same axis for a diagnostic view

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys

if len(sys.argv) != 2:
    print("Usage: python TracesWithScaling.py <data_file>")
    sys.exit(1)

data_file = sys.argv[1]

try:
    data = pd.read_csv("trace_example_output.adc")
    traces = np.array([data[column].values for column in data.columns])

    for trace in traces:
        x_values = np.arange(len(trace))
        plt.plot(x_values, trace, linewidth=0.5)

    plt.title("Simultaneous Trace Run")
    plt.ylabel("ADC Counts")
    plt.xlabel("Unscaled Time")
    plt.show()

except FileNotFoundError:
    print(f"Error: File '{data_file}' not found.")
    sys.exit(1)
except ValueError:
    print("Error: Invalid data format in the file.")
    sys.exit(1)
