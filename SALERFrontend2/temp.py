import commands_pb2

# Create and serialize TestTaskResponse
test_task_response = commands_pb2.TestTaskResponse(response_string="example string")
response = commands_pb2.Response(test_task_response=test_task_response)
serialized = response.SerializeToString()
print(f"Serialized TestTaskResponse (hex): {serialized.hex()}")

# Create and serialize InitHandelTaskResponse
init_handel_task_response = commands_pb2.InitHandelTaskResponse(xia_status=1)
response = commands_pb2.Response(init_handel_task_response=init_handel_task_response)
serialized = response.SerializeToString()
print(f"Serialized InitHandelTaskResponse (hex): {serialized.hex()}")