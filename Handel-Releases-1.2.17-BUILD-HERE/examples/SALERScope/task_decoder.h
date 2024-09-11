
#ifndef TASK_DECODER_H
#define TASK_DECODER_H

#include "commands.pb-c.h"

void handle_test_task(TestTask *task, int id);
void handle_init_handel_task(InitHandelTask *task, int id);
void handle_start_system_task(StartSystemTask *task, int id);
void handle_get_acquisition_value_task(GetAcquisitionValueTask *task, int id);
void handle_set_acquisition_value_task(SetAcquisitionValueTask *task, int id);
void handle_get_parameter_value_task(GetParameterValueTask *task, int id);
void handle_set_parameter_value_task(SetParameterValueTask *task, int id);
void handle_adjust_offset_task(AdjustOffsetTask *task, int id);
void handle_trace_task(TraceTask *task, int id);
void handle_listmode_start_task(ListmodeStartTask *task, int id);
void handle_listmode_stop_task(ListmodeStopTask *task, int id);
void handle_analog_gain_calibrate_task(AnalogGainCalibrateTask *task, int id);
void handle_disable_channel_task(DisableChannelTask *task, int id);
void handle_bias_scan_task(BiasScanTask *task, int id);
void handle_save_system_task(SaveSystemTask *task, int id);

void process_command(const uint8_t *data, size_t len);


#endif // TASK_DECODER_H