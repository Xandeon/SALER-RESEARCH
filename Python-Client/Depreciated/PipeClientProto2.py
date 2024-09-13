
# Benjamin Waters | CSM SALER Research | 5/30/2024
# file officially does not work : 6/7/2024


import time
from TimestampPrint import *
from Pipewrapper1 import PipeWrapper

init_timestamp(1, 0) # microseconds / no date

READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'    # inverted from the C side
WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

pipe_manager = PipeWrapper(READ_PIPE_NAME, WRITE_PIPE_NAME)


def send_command(command):
    pipe_manager.write(command.SerializeToString())


if __name__ == "__main__":

    time.sleep(3)

    pipe_manager.write("Hello From Python")

    time.sleep(3)

    response = pipe_manager.read()
    timestamped_print(response)



