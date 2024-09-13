
/*
    Benjamin Waters | CSM SALER Research | 6/7/2024 
*/

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tasks.h"
#include "handel_api_queue.h"
#include "timestamp_print.h"
#include "commands.pb-c.h"
#include "task_decoder.h"
#include "color_console.h"
#include "response_encoder.h"

/* prepares a test_task for the Handel API task Queue
*/
void handle_test_task(TestTask *task, int id){

    
    TestTaskArgs* args = NULL;
    if((args = (TestTaskArgs*)malloc(sizeof(TestTaskArgs))) == NULL){goto error;}
    
    args->type = TASK_TYPE_TEST;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->user_string = _strdup(task->user_string);
    
    if(args->user_string == NULL){
        goto error;
    }

    timestamped_printf("<handle_test_task>: User String: %s\n", args->user_string);

    HandelAPITask queue_task;
    queue_task.function = test_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_test_task>");

    goto done;

error:
    timestamped_printf("<handle_test_task>: There was an error preparing the API task\n");
    free(args->user_string);
    free(args);

done:
    return;
}

/* prepares a init_handel_task for the Handel API task Queue
*/
void handle_init_handel_task(InitHandelTask *task, int id){
    
    InitHandelTaskArgs* args = NULL;
    if((args = (InitHandelTaskArgs*)malloc(sizeof(InitHandelTaskArgs)))== NULL){goto error;}
    
    // init struct
    args->type = TASK_TYPE_INIT_HANDEL;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->filePath = NULL;
    args->xia_status = 0;
    args->other_err = 0;
    
    if((args->filePath = _strdup(task->filepath)) == NULL){goto error;}

    HandelAPITask queue_task;
    queue_task.function = init_handel_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_init_handel_task>");

    goto done;
error:
    timestamped_printf("<handle_init_handel_task>: There was an error preparing the API task\n");
    free(args->filePath);
    free(args);

done:
    return;
}

void handle_start_system_task(StartSystemTask *task, int id){
    StartSystemArgs* args = NULL;
    if((args = (StartSystemArgs*)malloc(sizeof(StartSystemArgs)))== NULL){goto error;}
    
    //init struct
    args->type = TASK_TYPE_START_SYSTEM;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->xia_status = 0;
    args->other_err = 0;

    //pack api task
    HandelAPITask queue_task;
    queue_task.function = start_system_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_start_system_task>");

    goto done;
error:
    timestamped_printf("<handle_start_system_task>: There was an error preparing the API task\n");
    free(args);
done: 
    return;
}

void handle_get_acquisition_value_task(GetAcquisitionValueTask *task, int id){
    GetAcquisitionValueArgs* args = NULL; 
    if((args = (GetAcquisitionValueArgs*)malloc(sizeof(GetAcquisitionValueArgs)))== NULL){goto error;}
    
    // init struct
    args = INIT__GetAcquisitionValueArgs();
    // set the user values
    args->task_id = id;
    args->detChan = task->detchan;
    if((args->name = _strdup(task->name)) == NULL){goto error;}

    //pack api task
    HandelAPITask queue_task;
    queue_task.function = get_acquisition_value_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_get_acquisition_value_task>");

    goto done;
error:
    timestamped_printf("<handle_get_acquisition_value_task>: There was an error preparing the API task\n");
    
    if(args != NULL){
        if (args->name != NULL) {
            free(args->name);  // Only free if _strdup succeeded
        }
        free(args);
    }

    send_memory_error(id);

done:
    return;
}

void handle_set_acquisition_value_task(SetAcquisitionValueTask *task, int id){
    SetAcquisitionValueArgs* args = NULL;
    if((args = (SetAcquisitionValueArgs*)malloc(sizeof(SetAcquisitionValueArgs)))== NULL){goto error;}

    args->type = TASK_TYPE_SET_ACQUISITION_VALUE;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->detChan = task->detchan;
    args->value = task->value;
    args->xia_status = 0;
    args->other_err = 0;
    if((args->name = _strdup(task->name)) == NULL){goto error;}

    HandelAPITask queue_task;
    queue_task.function = set_acquisition_value_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_set_acquisition_value_task>");

    goto done;
error:
    timestamped_printf("<handle_set_acquisition_value_task>: There was an error preparing the API task\n");
    
    if(args != NULL){
        if (args->name != NULL) {
            free(args->name);  // Only free if _strdup succeeded
        }
        free(args);
    }
    
    send_memory_error(id);
done:
    return;
}

void handle_get_parameter_value_task(GetParameterValueTask *task, int id){
    GetParameterValueArgs* args = NULL;
    if((args = (GetParameterValueArgs*)malloc(sizeof(GetParameterValueArgs)))== NULL){goto error;}

    args->type = TASK_TYPE_GET_PARAMETER_VALUE;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->detChan = task->detchan;
    args->value = 0;
    args->xia_status = 0;
    args->other_err = 0;
    if((args->name = _strdup(task->name)) == NULL){goto error;}
    
    HandelAPITask queue_task;
    queue_task.function = get_parameter_value_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_get_parameter_value_task>");

    goto done;
error:
    timestamped_printf("<handle_get_parameter_value_task>: There was an error preparing the API task\n");

    if(args != NULL){
        if (args->name != NULL) {
            free(args->name);  // Only free if _strdup succeeded
        }
        free(args);
    }
    
    send_memory_error(id);

done:
    return;
}

void handle_set_parameter_value_task(SetParameterValueTask *task, int id){
    SetParameterValueArgs* args = NULL;
    if((args = (SetParameterValueArgs*)malloc(sizeof(SetParameterValueArgs)))== NULL){goto error;}

    args->type = TASK_TYPE_SET_PARAMETER_VALUE;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->detChan = task->detchan;
    args->value = (unsigned short) task->value;
    timestamped_printf("<handle_set_parameter_value_task>: value: %u\n", args->value);
    
    args->xia_status = 0;
    args->other_err = 0;
    if((args->name = _strdup(task->name)) == NULL){goto error;}
    
    HandelAPITask queue_task;
    queue_task.function = set_parameter_value_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_set_parameter_value_task>");

    goto done;
error:
    timestamped_printf("<handle_set_parameter_value_task>: There was an error preparing the API task\n");

    if(args != NULL){
        if (args->name != NULL) {
            free(args->name);  // Only free if _strdup succeeded
        }
        free(args);
    }
    
    send_memory_error(id);

done:
    return;
}

void handle_adjust_offset_task(AdjustOffsetTask *task, int id) {
    AdjustOffsetArgs* args = NULL;
    if ((args = (AdjustOffsetArgs*)malloc(sizeof(AdjustOffsetArgs))) == NULL) { goto error; }
    
    args->type = TASK_TYPE_ADJUST_OFFSET;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->detChan = task->detchan;
    args->offset = task->offset;
    args->xia_status = 0;
    args->other_err = 0;

    //timestamped_printf("<handle_adjust_offset_task>: detChan: %d, offset: %f\n", args->detChan, args->offset);

    HandelAPITask queue_task;
    queue_task.function = adjust_offset_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_adjust_offset_task>");

    goto done;
error:
    timestamped_printf("<handle_adjust_offset_task>: There was an error preparing the API task\n");
    if(args != NULL){
        free(args);
    }
    
    send_memory_error(id);
done:
    return;
}

void handle_trace_task(TraceTask *task, int id) {
    TraceTaskArgs* args = NULL;
    if ((args = (TraceTaskArgs*)malloc(sizeof(TraceTaskArgs))) == NULL) { goto error; }
    
    args->type = TASK_TYPE_TRACE;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->detChan = task->detchan;
    args->sampling_interval = task->sampling_interval;

    args->num_channels = 0;
    args->trace_length = 0;
    args->elapsed_time = 0.0;
    args->timestamp = NULL;
    args->traces = NULL;
    args->xia_status = 0;
    args->other_err = 0;

    //timestamped_printf("<handle_trace_task>: Sampling Interval: %d\n", args->sampling_interval);

    HandelAPITask queue_task;
    queue_task.function = trace_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_trace_task>");

    goto done;
error:
    timestamped_printf("<handle_trace_task>: There was an error preparing the API task\n");
    if(args != NULL){
        free(args);
    }
    
    send_memory_error(id);
done:
    return;
}

void handle_listmode_start_task(ListmodeStartTask *task, int id){
    ListmodeStartTaskArgs* args = NULL;
    if((args = (ListmodeStartTaskArgs*)malloc(sizeof(ListmodeStartTaskArgs))) == NULL){goto error;}
    
    args->type = TASK_TYPE_LISTMODE_START;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->mode = task->mode;
    args->num_modules = task->num_modules;
    if((args->folder_path = _strdup(task->folder_path)) == NULL){goto error;}

    args->other_err = 0;
    args->xia_status = 0;

    timestamped_printf("<handle_listmode_start_task>: Mode: %d\n", args->mode);

    HandelAPITask queue_task;
    queue_task.function = listmode_start_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_listmode_start_task>");

    goto done;
error:
    timestamped_printf("<handle_listmode_start_task>: There was an error preparing the API task\n");
    
    if(args != NULL){
        free(args);
    }
    
    send_memory_error(id);
done:
    return;
}

void handle_listmode_stop_task(ListmodeStopTask *task, int id){

    //todo need way of knowing if listmode is running

    ListmodeStopTaskArgs* args = NULL;
    if((args = (ListmodeStopTaskArgs*)malloc(sizeof(ListmodeStopTaskArgs))) == NULL){goto error;}
    
    args->type = TASK_TYPE_LISTMODE_STOP;
    args->route = TASK_ROUTE_ASYNC_LISTMODE_STOP;
    args->task_id = id;

    args->other_err = 0;
    args->xia_status = 0;

    timestamped_printf("<handle_listmode_stop_task>: Task ID: %d\n", args->task_id);

    HandelAPITask queue_task;
    queue_task.function = listmode_stop_task;
    queue_task.argument = args;

    priority_queue_handel_api_task(&queue_task, "<handle_listmode_stop_task>");

    goto done;
error:
    timestamped_printf("<handle_listmode_stop_task>: There was an error preparing the API task\n");
    
    if(args != NULL){
        free(args);
    }
    
    send_memory_error(id);
done:
    return;
}

void handle_disable_channel_task(DisableChannelTask *task, int id){

    DisableChannelArgs* args = NULL;
    if((args = (DisableChannelArgs*)malloc(sizeof(DisableChannelArgs))) == NULL){goto error;}
    
    args->type = TASK_TYPE_DISABLE_CHANNEL;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->detChan = task->detchan;
    args->xia_status = 0;
    args->other_err = 0;

    timestamped_printf("<handle_disable_channel_task>: DetChan: %d\n", args->detChan);

    HandelAPITask queue_task;
    queue_task.function = disable_channel_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_disable_channel_task>");

    goto done;
error:
    timestamped_printf("<handle_disable_channel_task>: There was an error preparing the API task\n");
    
    if(args != NULL){
        free(args);
    }
    
    send_memory_error(id);

done:
    return;
}

void handle_analog_gain_calibrate_task(AnalogGainCalibrateTask *task, int id) {
    AnalogGainCalibrateArgs* args = NULL;
    if ((args = (AnalogGainCalibrateArgs*)malloc(sizeof(AnalogGainCalibrateArgs))) == NULL) {
        goto error;
    }

    args->type = TASK_TYPE_ANALOG_GAIN_CALIBRATE;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->detChan = task->detchan;
    args->scale_factor = task->scale_factor;
    args->xia_status = 0;
    args->other_err = 0;

    timestamped_printf("<handle_analog_gain_calibrate_task>: detChan: %d, scale_factor: %f\n", args->detChan, args->scale_factor);

    HandelAPITask queue_task;
    queue_task.function = analog_gain_calibrate_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_analog_gain_calibrate_task>");

    goto done;
error:
    timestamped_printf("<handle_analog_gain_calibrate_task>: There was an error preparing the API task\n");
    
    if(args != NULL){
        free(args);
    }
    
    send_memory_error(id);
done:
    return;
}

void handle_bias_scan_task(BiasScanTask *task, int id){

    BiasScanTaskArgs* args = NULL;
    if((args = (BiasScanTaskArgs*)malloc(sizeof(BiasScanTaskArgs))) == NULL){goto error;}
    
    args->type = TASK_TYPE_BIAS_SCAN;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = id;
    args->detChan = task->detchan;
    args->timestamp = NULL;
    args->num_channels = 32;
    args->scan_length = 0;
    args->noise_length = 0;
    args->scans = NULL;
    args->noise = NULL;
    args->xia_status = 0;
    args->other_err = 0;


    timestamped_printf("<handle_bias_scan_task>: detChan: %d\n", args->detChan);

    HandelAPITask queue_task;
    queue_task.function = bias_scan_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_bias_scan_task>");

    goto done;
error:
    timestamped_printf("<handle_bias_scan_task>: There was an error preparing the API task\n");
    if(args != NULL){
        free(args);
    }
    
    send_memory_error(id);
done:
    return;
}

void handle_save_system_task(SaveSystemTask *task, int id){

    SaveSystemArgs* args = NULL;
    if((args = (SaveSystemArgs*)malloc(sizeof(SaveSystemArgs))) == NULL){goto error;}

    args->type = TASK_TYPE_SAVE_SYSTEM;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->filepath = _strdup(task->filepath);
    args->xia_status = 0;
    args->other_err = 0;

    if(args->filepath == NULL){
        goto error;
    }

    InitializeCriticalSection(&args->cs);
    InitializeConditionVariable(&args->cv);
    args->task_complete = 0;

    //timestamped_printf("<handle_save_system_task>: File path: %s\n", args->filepath);

    HandelAPITask queue_task;
    queue_task.function = save_system_task;
    queue_task.argument = args;

    queue_handel_api_task(&queue_task, "<handle_save_system_task>");

    goto done;
error:
    timestamped_printf("<handle_save_system_task>: There was an error preparing the API task\n");
    if(args != NULL){
        if (args->filepath != NULL) {
            free(args->filepath);  // Only free if _strdup succeeded
        }
        free(args);
    }
    
    send_memory_error(id);
done:
    return;
}


void process_command(const uint8_t *data, size_t len) {
    Command *command = command__unpack(NULL, len, data);
    if (command == NULL) {
        setConsoleColor(CMD_COLOR_RED);
        timestamped_printf("<process_command>: Failed to parse command.\n");
        setConsoleColor(CMD_COLOR_RED);
        return;
    }

    switch (command->command_case) {
        case COMMAND__COMMAND_TEST_TASK:
            handle_test_task(command->test_task, command->id);
            break;
        case COMMAND__COMMAND_INIT_HANDEL_TASK:
            handle_init_handel_task(command->init_handel_task, command->id);
            break;
        case COMMAND__COMMAND_GET_ACQUISITION_VALUE_TASK:
            handle_get_acquisition_value_task(command->get_acquisition_value_task, command->id);
            break;
        case COMMAND__COMMAND_START_SYSTEM_TASK:
            handle_start_system_task(command->start_system_task, command->id);
            break;
        case COMMAND__COMMAND_SET_ACQUISITION_VALUE_TASK:
            handle_set_acquisition_value_task(command->set_acquisition_value_task, command->id);
            break;
        case COMMAND__COMMAND_GET_PARAMETER_VALUE_TASK:
            handle_get_parameter_value_task(command->get_parameter_value_task, command->id);
            break;
        case COMMAND__COMMAND_SET_PARAMETER_VALUE_TASK:
            handle_set_parameter_value_task(command->set_parameter_value_task, command->id);
            break;
        case COMMAND__COMMAND_ADJUST_OFFSET_TASK:
            handle_adjust_offset_task(command->adjust_offset_task, command->id);
            break;
        case COMMAND__COMMAND_TRACE_TASK:
            handle_trace_task(command->trace_task, command->id);
            break;
        case COMMAND__COMMAND_LISTMODE_START_TASK:
            handle_listmode_start_task(command->listmode_start_task, command->id);
            break;
        case COMMAND__COMMAND_LISTMODE_STOP_TASK:
            handle_listmode_stop_task(command->listmode_stop_task, command->id);
            break;
        case COMMAND__COMMAND_ANALOG_GAIN_CALIBRATE_TASK:
            handle_analog_gain_calibrate_task(command->analog_gain_calibrate_task, command->id);
            break;
        case COMMAND__COMMAND_DISABLE_CHANNEL_TASK:
            handle_disable_channel_task(command->disable_channel_task, command->id);
            break;
        case COMMAND__COMMAND_BIAS_SCAN_TASK:
            handle_bias_scan_task(command->bias_scan_task, command->id);
            break;
        case COMMAND__COMMAND_SAVE_SYSTEM_TASK:
            handle_save_system_task(command->save_system_task, command->id);
            break;
        default:
            timestamped_printf("<process_command>: Unknown command.\n");
            break;
    }

    command__free_unpacked(command, NULL);
}







