
# benjamin Waters |CSM SALER Research | 6/7/2024
import time

import commands_pb2
from PipeManager import PipeWrapper
from TimestampPrint import *


init_timestamp(1, 0) # microseconds / no date

READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'    # inverted from the C side
WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

pipe_manager = PipeWrapper(READ_PIPE_NAME, WRITE_PIPE_NAME)


# test task from commands
test_task = commands_pb2.Command(test_task=commands_pb2.TestTask(user_string="BAZINGA"))
init_task = commands_pb2.Command(init_handel_task=commands_pb2.InitHandelTask(filePath="ffs2.ini"))

def send_command(command):
    serialized_command = command.SerializeToString()
    timestamped_print(f"Serialized command (hex): {serialized_command.hex()}")
    pipe_manager.write(command=serialized_command)

if __name__ == "__main__":
    send_command(test_task)
    time.sleep(1)
    response = pipe_manager.read()
    print(response)

    time.sleep(2)
    send_command(init_task)
    response = pipe_manager.read()
    print(response)




