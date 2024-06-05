

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


num_columns = 32
num_rows = 4096
num_traces = 60 # defined in corresponding config file for run
data_file = 'traces10.bin'


with open(data_file, 'rb') as f:
    binary_data = np.fromfile(f, dtype=np.uint16)

# Reshape the binary data into a 2D array with the correct shape
binary_data = binary_data.reshape(-1, num_columns)

# Create a DataFrame from the reshaped binary data
df = pd.DataFrame(binary_data)

# Add a column for trace number (assuming each new capture starts with a new trace)
trace_column = np.repeat(np.arange(len(df) // num_rows), num_rows)
df.insert(0, 'Trace', trace_column)

# Set column names for easier indexing
df.columns = ['Trace'] + [f'Column_{i+1}' for i in range(num_columns)]

# Now you can index the DataFrame by trace and column
# For example, to access trace 0, column 1:
print(df.loc[df['Trace'] == 0, 'Column_1'])


# plotting -------------------------------------------------------------------------------------------------

# Define the range of traces you want to plot
start_trace = 0
end_trace = 60  # Adjust this as needed

# Get the traces within the specified range from the DataFrame
traces_to_plot = df[(df['Trace'] >= start_trace) & (df['Trace'] <= end_trace)]

# Create a figure and axis object
fig, ax = plt.subplots(figsize=(10, 6))

# Loop over all columns and plot each trace within the specified range

x_values = np.arange(4096)

for trace_num, trace_data in traces_to_plot.groupby('Trace'):
    for col in range(1, num_columns + 1):
        ax.plot(x_values, trace_data[f'Column_{col}'], label=f'Trace {trace_num}, Column {col}')

# Add labels and legend
ax.set_xlabel('Sample Index')
ax.set_ylabel('Value')
ax.set_title(f'Plot of Traces Captures {start_trace} to {end_trace}')

# Show the plot
plt.show()