

# Benjamin Waters | CSM SALER Research | 7/22/2024

# for running tests with the Be7 chip, for testing of photoresist implantation method at livermore

from TimestampPrint import timestamped_print, init_timestamp
import argparse
import time
import PipeManager2

if __name__ == "__main__":

    READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'  # inverted from the C side
    WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

    init_timestamp(1, 0)

    pipes = PipeManager2.PipeManager(READ_PIPE_NAME, WRITE_PIPE_NAME)

    parser = argparse.ArgumentParser(description='Provide a file path for the system task.')
    parser.add_argument('--file_path', type=str, help='The file path to the configuration file.')
    parser.add_argument('--save_folder', default='.', type=str, help='The location to save the listmode output files, e.g. C:\\users\\you\\save_location')
    parser.add_argument('--num_detectors', default=1, type=int, help='Number of detectors in the system')
    #parser.add_argument('--duration', type=int, help='The duration to run listmode in seconds.')
    parser.add_argument('--sampling_interval', type=int, default=20, help='The sampling interval provided in nanoseconds, min=20ns')
    parser.add_argument('--TRACELEN', type=int, default=4096, help='The trace length')
    parser.add_argument('--trace_trigger_position', type=int, default=64, help='The position of the trigger in the trace frame')
    parser.add_argument('--offset', type=int, default=128, help='vertical offset of traces')

    args = parser.parse_args()

    if args.file_path:
        pipes.init_handel_task_command(file_path=args.file_path)
        time.sleep(1)   # todo add these to senders directly if neccesary / fix callback race condition
        response = pipes.start_system_task_command()
        time.sleep(1)

        if response.xia_status != 0 or response.other_err != 0:
            timestamped_print("<main>: There was an issue starting the system>")
            exit(1)
        timestamped_print("<main>: system initialized successfully")

    else:
        timestamped_print("<main>: system was not initialized from command line")

    pipes.trace_task_command(0, args.sampling_interval)

    input("did one trace, press enter to continue")

    for i in range(32):
        pipes.adjust_offset_task_command(i, args.offset)

    input("Set diagnostic offset, press enter to continue")

    # set these acquisition values before starting the run
    # at livermore there is only 1 detector
    pipes.set_parameter_value_task(0, "TRACELEN", args.TRACELEN)
    pipes.set_parameter_value_task(0, "PULSERENA", 0)  # Disable pulser
    pipes.set_parameter_value_task(0, "AMRELAY", 1)    # open the relay
    pipes.set_acquisition_value_task_command(detChan=-1, name="mapping_mode", value=3.0)
    pipes.set_acquisition_value_task_command(detChan=-1, name="list_mode_variant", value=11)
    pipes.set_acquisition_value_task_command(detChan=-1, name="num_map_pixels", value=0)
    pipes.set_acquisition_value_task_command(detChan=-1, name="num_map_pixels_per_buffer", value=-1)
    pipes.set_acquisition_value_task_command(-1, "trace_trigger_position", args.trace_trigger_position)

    input("Set up listmode settings, press enter to continue")

    pipes.trace_task_command(detChan=0, sampling_interval=args.sampling_interval)  # to put the settings i

    input("did a another trace, press enter to continue")

    for i in range(32):
        pipes.adjust_offset_task_command(i, args.offset)

    pipes.trace_task_command(detChan=0, sampling_interval=args.sampling_interval)

    input("Setup Complete, Press enter to continue")

    # disable bad channels channels
    #bad_channels = [15, 16, 23, 25, 30, 31, 24, 1, 10, 22, 26] # bad for this chip

    #for channel in bad_channels:
    #    pipes.disable_channel_task_command(detChan=channel)

    input("Channel disable settings Press Enter to continue...")

    pipes.listmode_start_task_command(mode=1, num_modules=args.num_detectors, folder_path=args.save_folder)
    #
    # # Pause until the user presses Enter
    input("Press Enter to stop the run...")
    #
    pipes.listmode_stop_task_command()

    time.sleep(3)
    # try:
    #     while True:
    #         time.sleep(1)
    # except KeyboardInterrupt:
    #     pipes.close()
    #     timestamped_print("Main program terminated")