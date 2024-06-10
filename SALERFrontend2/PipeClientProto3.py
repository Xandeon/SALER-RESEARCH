
# benjamin Waters |CSM SALER Research | 6/7/2024
import time

from commands_pb2 import *
from PipeManager import PipeWrapper
from TimestampPrint import *
from IPC_tables import *


init_timestamp(1, 0) # microseconds / no date

READ_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeWrite'    # inverted from the C side
WRITE_PIPE_NAME = r'\\.\pipe\SALERInterfacePipeRead'

pipe_manager = PipeWrapper(READ_PIPE_NAME, WRITE_PIPE_NAME)


def send_command(command_name):
    command = command_handlers.get(command_name)
    if command:
        serialized_command = command.SerializeToString()
        timestamped_print(f"Serialized command (hex): {serialized_command.hex()}")
        pipe_manager.send_command(serialized_command)
    else:
        print(f"Unknown command: {command_name}")


def process_response(serialized_response):

    # Debug print to verify the response data
    timestamped_print(f"Serialized response (hex): {serialized_response.hex()}")
    timestamped_print(f"serialized response: {serialized_response}")
    timestamped_print(f"Serialized response length: {len(serialized_response)}")

    response = commands_pb2.Response()
    try:
        response.ParseFromString(serialized_response)
    except Exception as e:
        timestamped_print(f"Error parsing response: {e}")
        return

    if response.HasField('test_task_response'):
        handler = response_handlers.get("test_task_response")
        handler(response.test_task_response)
    elif response.HasField('init_handel_task_response'):
        handler = response_handlers.get("init_handel_task_response")
        handler(response.init_handel_task_response)
    else:
        print("Unknown response")

def create_known_good_message():
    response = commands_pb2.Response()
    response.init_handel_task_response.xia_status = 0
    response.init_handel_task_response.other_err = 1
    serialized_response = response.SerializeToString()
    timestamped_print(f"Known good serialized response (hex): {serialized_response.hex()}")
    timestamped_print(f"Known good serialized response (raw bytes): {serialized_response}")
    return serialized_response


if __name__ == "__main__":

    send_command("test_task")
    time.sleep(1)
    serialized_response = pipe_manager.read()
    process_response(serialized_response)

    time.sleep(2)
    send_command("init_handel_task")
    time.sleep(1)
    serialized_response = pipe_manager.read()
    process_response(serialized_response)

    create_known_good_message()




