

# Benjamin Waters | CSM SALER Research | 7/2/2024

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
    parser.add_argument('--duration', type=int, help='The duration to run listmode in seconds.')
    parser.add_argument('--sampling_interval', type=int, default=20, help='The sampling interval provided in nanoseconds, min=20ns')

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

    # set these acquisition values before starting the run

    for i in range(args.num_detectors):
        pipes.set_parameter_value_task(i*32, "TRACELEN", 4096)
        pipes.set_parameter_value_task(i * 32, "PULSERENA", 1)  # enable pulser
        pipes.adjust_offset_task_command(i * 32, 512)
        pipes.set_acquisition_value_task_command(detChan=-1, name="mapping_mode", value=3.0)
        pipes.set_acquisition_value_task_command(detChan=-1, name="list_mode_variant", value=11)
        pipes.set_acquisition_value_task_command(detChan=-1, name="num_map_pixels", value=0)
        pipes.set_acquisition_value_task_command(detChan=-1, name="num_map_pixels_per_buffer", value=-1)
        pipes.set_acquisition_value_task_command(-1, "trace_trigger_position", 32)
        pipes.trace_task_command(detChan=i*32, sampling_interval=args.sampling_interval) # to put the settings in

    pipes.disable_channel_task_command(module=0, detChan=10)
    pipes.disable_channel_task_command(module=2, detChan=12)
    pipes.disable_channel_task_command(module=3, detChan=46)
    pipes.disable_channel_task_command(module=1, detChan=74)
    pipes.disable_channel_task_command(module=67, detChan=110)

    input("Press Enter to continue...")

    pipes.listmode_start_task_command(mode=1, num_modules=args.num_detectors, folder_path=args.save_folder)
    #
    # # Pause until the user presses Enter
    input("Press Enter to stop the run...")
    #
    pipes.listmode_stop_task_command()

    #for i in range(4):
    #pipes.set_acquisition_value_task_command(i*32, "trace_trigger_position", 32)


    # try:
    #     while True:
    #         time.sleep(1)
    # except KeyboardInterrupt:
    #     pipes.close()
    #     timestamped_print("Main program terminated")