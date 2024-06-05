# # Benjamin Waters | SALER Research | February 2024
# # Algorithm Development

# This is an engineering utility to see the performance output pre gui
# This is a real thrown together piece of crap :)

import sys
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


def read_csv_and_store(csv_file_path):
    # Initialize an empty list to store the columns
    columns = []

    # Open the CSV file using a context manager
    with open(csv_file_path, 'r', newline='') as csv_file:
        # Create a CSV reader object
        csv_reader = csv.reader(csv_file)

        # Iterate over each row in the CSV file
        for row in csv_reader:
            # Append each value to the corresponding column
            for i, value in enumerate(row):
                if len(columns) <= i:
                    columns.append([])
                columns[i].append(value)

    return columns

def plot_all_channels(channel_list, plot_title='Performance Scan (unscaled data)', zeros=False):
    # plot each channel in a subplot specifically for 128 pixel chips
    # does not place spatially with respect to actual chip layout or same ground-plane

    plt.figure(figsize=(12, 6))
    # Add a singular title above all subplots
    plt.figtext(0.5, 0.93, plot_title, ha='center', va='center', fontsize=16)
    plt.tight_layout(rect=[0, 0.03, 1, 0.93])

    # Get the length of the chosen column
    column_length = len(channel_list[0])
    # Create a range of x-values using numpy.arange()
    x_values = np.arange(column_length)

    i = 1
    for chan in channel_list:
        plt.subplot(4, 8, i)
        plt.axis('off')

        plt.axvline(x=0, color='black', linestyle='--', linewidth=0.5)  # plot y-axis
        plt.axhline(y=0, color='black', linestyle='--', linewidth=0.5)  # plot x-axis
        plt.plot(x_values, chan, label="Channel: {}".format(i))     # plot scan

        # Add labels and rectangle frame around plots
        plt.text(0.2, 0.8, i.__str__(), ha='center', va='center', transform=plt.gca().transAxes, fontsize=8)
        plt.gca().add_patch(
            Rectangle((0, 0), 1, 1, transform=plt.gca().transAxes, linewidth=1, edgecolor='black', facecolor='none'))
        if i == 32:
            break
        else:
            i += 1

    plt.show(block=False)


if len(sys.argv) != 2:
    print("Usage: python FastTestPlot.py <data_file>")
    sys.exit(1)

data_file = sys.argv[1]

# Read the data from the specified file
try:
    data = read_csv_and_store(data_file)
    plot_all_channels(data)
    plt.show()

except FileNotFoundError:
    print(f"Error: File '{data_file}' not found.")
    sys.exit(1)
except ValueError:
    print("Error: Invalid data format in the file.")
    sys.exit(1)


