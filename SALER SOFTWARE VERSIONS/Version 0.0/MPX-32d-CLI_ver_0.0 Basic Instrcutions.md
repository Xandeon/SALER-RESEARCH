---

# MPX-32d-CLI_ver_0.0 Basic Use Instructions

## IMPORTANT NOTES:

- **Use the `help` command** to get any information necessary about running a command.
- **Save files** in the same directory as the `mpx_32d_CLI.exe`. There is currently a bug that allows saving in another directory to work sometimes, but not all the time.
- **Do not attempt to overwrite files** with the `tracecont` function. It does not properly overwrite the `.bin` file and sometimes breaks when trying to find an existing file.
- The `trace` standalone command is in a **barely functional state** and should be avoided.
- `TracesWithScaling.py` does not have scaling.
- **Before using the command-line-interface**, use ProSpect to set the zeros and biases for each channel.

## BIAS SCANS:

There is no bias or zero setting functionality implemented in this version of the CLI. You can perform a bias scan however using the this method:

1. **Navigate into the staging folder** and launch the `mpx_32d_CLI.exe`.
2. **Input the following commands:**
   ```
   init [config-file-path.ini] 
   start  
   relay on
   biasscan [channel 0-31] [bias-save-file-path]
   ```
3. **In a separate terminal navigate to the CLI directory:** 
   ```
   python FastTestPlot.py [bias-save-file-path]
   ```
   
Follow the same steps to perform a performance scan on all 32 channels with the `perfscan` command. Use a different plotting command in a separate terminal:
```
python PerfScanFastPlot.py [perfscan-file-path.csv]
```

## Trace Capture:

**Before using the command-line-interface**, use ProSpect to set the zeros and biases for each channel. Save the ini file in the directory with the `mpx-32d-CLI.exe`. Follow this process to set up a continuous trace capture:

1. **Input the following commands:**
   ```
   init [your-config-file.ini]
   start
   pulser off 
   ```
2. **Use the `traceall` command** to get the settings right. The only settings you may need to modify and test are the `sampling_interval`, and `trace_trigger_position`. The sampling interval is in nanoseconds, and the trace trigger position is in ADC units 0-255. 128 will center the trace. A recommended value is 50. Leave the rest as default with -1.
   ```
   traceall [filepath.csv] [sampling_interval] -1 [trace_trigger_position] -1 -1 -1 -1 
   ```
   Here is a recommended setting:
   ```
   traceall [traceall_filepath.csv] 100 -1 50 -1 -1 -1 -1 -1
   ```
3. **In a separate terminal navigate to the CLI directory:** 
   ```
   python TracesWithScaling.py [traceall_filepath.csv]
   ```
4. **Repeat steps 2 and 3** modifying the sampling interval until the output is reasonable.
5. **Start a continuous trace:**
   ```
   tracecont [config_info_file.txt] [traces_file.bin] [sampling_interval] [trace_trigger_position] [num_traces]
   ```
   This will capture the specified number of traces and append them to the traces_file.bin file. Other important information such as the sampling interval will be written to the specified config file. **THERE IS NOTHING STOPPING THIS FROM FILLING YOUR ENTIRE DISK.** Each trace is 256 kB. 4000 traces is around a gigabyte. The current implementation can take about 15-20 traces per second. Take care to pick an appropriate amount of traces.

There is an example of how to read the output into a pandas dataframe in python in the `ReadBinaryTraces.py` file. The binary output of `tracecont` is written as follows:

```
|         | Chan 0     | Chan 1     | Chan 2     | ... | Chan 31    |
|---------|------------|------------|------------|-----|------------|
| Row 0   | Column 0   | Column 1   | Column 2   | ... | Column 31  |
| ...     | ...        | ...        | ...        | ... | ...        |
| Row 4095| Column 0   | Column 1   | Column 2   | ... | Column 31  |


```

Where each column represents a trace on that channel at the same time as all the other columns. Each column is 2 bytes (16 bits) wide and represents an 'unsigned int' or 'uint16'. Every 4096 rows a new trace capture is appended directly to the last.

##4096 is no longer true and the file size is different. this is dependant on TRACELEN
___

Benjamin Waters | SALER Research | Colorado School of Mines | Febuary 2024
