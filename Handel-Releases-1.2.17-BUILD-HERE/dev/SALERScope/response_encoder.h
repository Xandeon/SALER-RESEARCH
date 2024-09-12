

/*
    Benjamin Waters | CSM SALER Research | 6/8/2024
*/


#ifndef RESPONSE_ENCODER_H
#define RESPONSE_ENCODER_H

#include "tasks.h"
#include "commands.pb-c.h"

int dummy_function(void);

void send_memory_error(int task_id);

void send_test_task_response(TestTaskArgs* args);
void send_init_handel_task_response(InitHandelTaskArgs* args);
void send_get_acquisition_value_task_response(GetAcquisitionValueArgs* args);
void send_set_acquisition_value_task_response(SetAcquisitionValueArgs* args);
void send_get_parameter_value_task_response(GetParameterValueArgs* args);
void send_set_parameter_value_task_response(SetParameterValueArgs* args);
void send_adjust_offset_task_response(AdjustOffsetArgs* args);
void send_trace_task_response(TraceTaskArgs* args);
void send_listmode_start_task_response(ListmodeStartTaskArgs* args);
void send_listmode_stop_task_response(ListmodeStopTaskArgs* args);
void send_analog_gain_calibrate_task_response(AnalogGainCalibrateArgs* args);
void send_bias_scan_task_response(BiasScanTaskArgs* args);
void send_save_system_task_response(SaveSystemArgs* args);

void process_response(TaskWrapper *task_wrapper);
void serialize_and_send_response(ProtobufCMessage *inner_message, Response__ResponseCase response_case, int id);


#endif // RESPONSE_ENCODER_H