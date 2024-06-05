
import sys
import matplotlib.pyplot as plt

if len(sys.argv) != 2:
    print("Usage: python FastTestPlot.py <data_file>")
    sys.exit(1)

data_file = sys.argv[1]

# Initialize empty lists to store data
x_values = []
y_values = []

# Read the data from the specified file
try:
    with open(data_file, "r") as file:
        for line in file:
            value = float(line.strip())  # Convert each line to a float
            x_values.append(len(x_values) + 1)  # X-axis: index of the data point
            y_values.append(value)  # Y-axis: the value from the file

    # Create a plot
    plt.plot(x_values, y_values, linestyle='-')
    plt.ylim(min(y_values)-200, max(y_values)+200)
    plt.grid(True)
    plt.xlabel("Data Point Index")
    plt.ylabel("Value")
    plt.title("Fast Plot of Data")

    # Show the plot
    plt.show()

except FileNotFoundError:
    print(f"Error: File '{data_file}' not found.")
    sys.exit(1)
except ValueError:
    print("Error: Invalid data format in the file.")
    sys.exit(1)