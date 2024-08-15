
from PipeManager2 import PipeManager
import customtkinter as ctk
from TimestampPrint import timestamped_print, init_timestamp
import os
import time
import argparse

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme('themes/vampire.json')
mpl_theme = "themes/basic_dark.mplstyle"
init_timestamp(1, 0)

if __name__ == '__main__':

    READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'  # inverted from the C side
    WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

    init_timestamp(1, 0)

    # launch SALERScope
    salerscope_path = '..\\Handel-Releases-1.2.17-BUILD-HERE\\scons-out\\rel-x86\\staging\\SALERScope.exe'

    try:
        os.system(f'start {salerscope_path}')
    except Exception as e:
        timestamped_print(f"{e}")

    pipes = PipeManager(READ_PIPE_NAME, WRITE_PIPE_NAME)

    parser = argparse.ArgumentParser(description='Runs listmode for.')
    parser.add_argument('--file_path', type=str, help='The file path to the configuration file.')
    parser.add_argument('--save_folder', default='.', type=str,
                        help='The location to save the listmode output files, e.g. C:\\users\\you\\save_location')
    parser.add_argument('--num_detectors', default=1, type=int, help='Number of detectors in the system')
    # parser.add_argument('--duration', type=int, help='The duration to run listmode in seconds.')
    parser.add_argument('--sampling_interval', type=int, default=20,
                        help='The sampling interval provided in nanoseconds, min=20ns')
    parser.add_argument('--TRACELEN', type=int, default=4096, help='The trace length')
    parser.add_argument('--trace_trigger_position', type=int, default=64,
                        help='The position of the trigger in the trace frame')
    parser.add_argument('--offset', type=int, default=512, help='vertical offset of traces')
    parser.add_argument('--pulser', type=int, default=0, help='pulser setting')

    args = parser.parse_args()

    if args.file_path:
        pipes.init_handel_task_command(file_path=args.file_path)
        time.sleep(1)  # todo add these to senders directly if neccesary / fix callback race condition
        response = pipes.start_system_task_command()
        time.sleep(1)

        if response.xia_status != 0 or response.other_err != 0:
            timestamped_print("<main>: There was an issue starting the system>")
            exit(1)
        timestamped_print("<main>: system initialized successfully")

    else:
        timestamped_print("<main>: system was not initialized from command line")

    pipes.trace_task_command(0, args.sampling_interval)

    time.sleep(2)

    pipes.adjust_offset_task_command(0, args.offset)

    input("Set diagnostic offset, press enter to continue")

    # set these acquisition values before starting the run
    # at livermore there is only 1 detector
    pipes.set_parameter_value_task(0, "TRACELEN", args.TRACELEN)
    pipes.set_parameter_value_task(0, "PULSERENA", args.pulser)  # Disable pulser
    pipes.set_parameter_value_task(0, "AMRELAY", 1)  # open the relay
    pipes.set_acquisition_value_task_command(detChan=-1, name="mapping_mode", value=3.0)
    pipes.set_acquisition_value_task_command(detChan=-1, name="list_mode_variant", value=11)
    pipes.set_acquisition_value_task_command(detChan=-1, name="num_map_pixels", value=0)
    pipes.set_acquisition_value_task_command(detChan=-1, name="num_map_pixels_per_buffer", value=-1)
    pipes.set_acquisition_value_task_command(-1, "trace_trigger_position", args.trace_trigger_position)

    input("Set up listmode settings, press enter to continue")

    pipes.trace_task_command(detChan=0, sampling_interval=args.sampling_interval)  # to put the settings i

    time.sleep(2)

    pipes.adjust_offset_task_command(0, args.offset)

    pipes.trace_task_command(detChan=0, sampling_interval=args.sampling_interval)

    input("Setup Complete, Press enter to Start Listmode")

    pipes.listmode_start_task_command(mode=1, num_modules=args.num_detectors, folder_path=args.save_folder)
    #
    # # Pause until the user presses Enter
    input("Press Enter to stop the run...")
    #
    pipes.listmode_stop_task_command()

    time.sleep(3)





