
# Benjamin Waters | CSM SALER Research | 7/22/2024

# for running tests of bias scan at livermore while we have cold chips

from TimestampPrint import timestamped_print, init_timestamp
import argparse
import time
import PipeManager2

if __name__ == "__main__":

    READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'  # inverted from the C side
    WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

    init_timestamp(1, 0)

    pipes = PipeManager2.PipeManager(READ_PIPE_NAME, WRITE_PIPE_NAME)

    parser = argparse.ArgumentParser(description='Runs listmode for.')
    parser.add_argument('--file_path', type=str, help='The file path to the configuration file.')
    parser.add_argument('--num_detectors', default=1, type=int, help='Number of detectors in the system')

    parser.add_argument('--bias_scan_start_offset', default=-500, type=int, help='the bias scan start offset, uV')
    parser.add_argument('--bias_scan_step_size', default=1, type=int, help='bias scan step size, uV')
    parser.add_argument('--bias_scan_steps', default=1000, type=int, help='number of scan steps, uV')
    parser.add_argument('--bias_scan_wait_time', default=10, type=int, help='wait time between steps, ms')

    parser.add_argument('--offset', type=int, default=512, help='vertical offset of traces')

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

    pipes.adjust_offset_task_command(0, args.offset)

    input("Set diagnostic offset, press enter to continue")

    # set these acquisition values before starting the run
    # at livermore there is only 1 detector
    pipes.set_parameter_value_task(0, "TRACELEN", args.TRACELEN)
    pipes.set_parameter_value_task(0, "PULSERENA", 0)  # Disable pulser
    pipes.set_parameter_value_task(0, "AMRELAY", 1)    # open the relay
    pipes.set_acquisition_value_task_command(detChan=-1, name="bias_scan_start_offset", value=args.bias_scan_start_offset)
    pipes.set_acquisition_value_task_command(detChan=-1, name="bias_scan_step_size", value=args.bias_scan_step_size)
    pipes.set_acquisition_value_task_command(detChan=-1, name="bias_scan_steps", value=args.bias_scan_steps)
    pipes.set_acquisition_value_task_command(detChan=-1, name="bias_scan_wait_time", value=args.bias_scan_wait_time)
    pipes.set_acquisition_value_task_command(-1, "trace_trigger_position", args.trace_trigger_position)

    input("Set up bias scan initial settings, press enter to continue")

    pipes.bias_scan_task_command(detChan=0)

    # try:
    #     while True:
    #         time.sleep(1)
    # except KeyboardInterrupt:
    #     pipes.close()
    #     timestamped_print("Main program terminated")