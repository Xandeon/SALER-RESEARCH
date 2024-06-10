
# Benjamin Waters | CSM SALER Research | 6/9/2024
import time

import commands_pb2
from PipeManager import PipeWrapper
from TimestampPrint import *
from ipc_tables import *


init_timestamp(1, 0) # microseconds / no date

READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'    # inverted from the C side
WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

pipe_manager = PipeWrapper(READ_PIPE_NAME, WRITE_PIPE_NAME)

def send_command(command : commands_pb2.Command):
    try:
        serial_command = command.SerializeToString()
        pipe_manager.write(serial_command)
    except Exception as e:
        timestamped_print(f'<send_command>: Error{e}')

def process_response(serial_response: bytes):

    response = commands_pb2.Response()
    try:
        response.ParseFromString(serial_response)
    except Exception as e:
        timestamped_print(f'<process_response>: Error{e}')

    var_return = []
    for key in response_handlers.keys():
        if response.HasField(key):
            function = response_handlers[key]
            var_return = function(response)
    return var_return


if __name__ == '__main__':
    time.sleep(1)
    send_command(test_task_command("HELLO"))
    time.sleep(1)
    process_response(pipe_manager.read())
    time.sleep(1)
    send_command(test_task_command("GOOFY"))
    time.sleep(1)
    process_response(pipe_manager.read())
    time.sleep(1)
    send_command(test_task_command("ASS"))
    time.sleep(1)
    process_response(pipe_manager.read())
    time.sleep(1)
    send_command(test_task_command("Time for a challenge"))
    time.sleep(1)
    process_response(pipe_manager.read())
    time.sleep(1)
    send_command(test_task_command("bruh"))
    time.sleep(1)
    process_response(pipe_manager.read())
    time.sleep(1)
    send_command(test_task_command("\t\t\t\tGLIZZY \t\t\t GLIZZY"))
    time.sleep(1)
    process_response(pipe_manager.read())

    time.sleep(1)

    send_command(test_task_command("\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   ))


    time.sleep(1)
    send_command(test_task_command("\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"
                                   "\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY\tGLIZZY"))

    time.sleep(1)
    process_response(pipe_manager.read())

    time.sleep(1)
    send_command(test_task_command("newline: \n did you survive?"))
    time.sleep(1)
    process_response(pipe_manager.read())

    time.sleep(1)
    send_command(test_task_command("null terminator: \0 did you survive?")) # second part of the string is lost
    time.sleep(1)
    process_response(pipe_manager.read())

