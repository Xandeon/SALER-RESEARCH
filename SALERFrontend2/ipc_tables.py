

# Benjamin Waters | CSM SALER Research | 6/8/2024

import commands_pb2
from TimestampPrint import *

def handle_test_task_response(response):
    timestamped_print(f"TestTaskResponse: {response.response_string}")

def handle_init_handel_task_response(response):
    timestamped_print(f"InitHandelTaskResponse: xia_status={response.xia_status}, other_err={response.other_err}")

# todo make command wrappers for user to send values such as "example string" and "filepath"
command_handlers = {
    "test_task": commands_pb2.Command(test_task=commands_pb2.TestTask(user_string="example string")),
    "init_handel_task": commands_pb2.Command(init_handel_task=commands_pb2.InitHandelTask(filePath="ffs2.ini")),
}

response_handlers = {
    "test_task_response": handle_test_task_response,
    "init_handel_task_response": handle_init_handel_task_response,
}


