
/* 6/8/2024
*/
// it is CRITICAL that all fields of responses are initialized

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "timestamp_print.h"
#include "frontend_pipe_manager.h"
#include "tasks.h"
#include "response_encoder.h"
#include "commands.pb-c.h"

int dummy_function(void){
    timestamped_printf("<dummy function>");
    int a = 0;
    int b = 2;
    int c = a + b;
    return c;
}

// this skips the api queue and just goes straight to serialize and send response
void send_memory_error(int task_id){
    MemoryErrorResponse memory_error_response = MEMORY_ERROR_RESPONSE__INIT;

    serialize_and_send_response((ProtobufCMessage*)&memory_error_response,
                                RESPONSE__RESPONSE_MEMORY_ERROR_RESPONSE, 
                                task_id);

}

/* Function to encode and send TestTaskResponse
*/ 
void send_test_task_response(TestTaskArgs* args){
    TestTaskResponse test_task_response = TEST_TASK_RESPONSE__INIT;
    test_task_response.response_string = args->user_string;

    serialize_and_send_response((ProtobufCMessage*)&test_task_response,
                                RESPONSE__RESPONSE_TEST_TASK_RESPONSE, 
                                args->task_id);
    
    // unique to each task
    free(args->user_string);
    free(args);
}

/* Function to encode and send InitHandelTaskResponse
*/
void send_init_handel_task_response(InitHandelTaskArgs* args){
    InitHandelTaskResponse init_handel_task_response = INIT_HANDEL_TASK_RESPONSE__INIT;
    init_handel_task_response.xia_status = args->xia_status;
    init_handel_task_response.other_err = args->other_err;


    serialize_and_send_response((ProtobufCMessage*)&init_handel_task_response,
                                RESPONSE__RESPONSE_INIT_HANDEL_TASK_RESPONSE, 
                                args->task_id);

    // unique to each task
    free(args->filePath);
    free(args);
}

void send_start_system_task_response(StartSystemArgs* args){

    StartSystemTaskResponse start_system_task_response = START_SYSTEM_TASK_RESPONSE__INIT;
    start_system_task_response.xia_status = args->xia_status;
    start_system_task_response.other_err = args->other_err;

    serialize_and_send_response((ProtobufCMessage*)&start_system_task_response,
                                RESPONSE__RESPONSE_START_SYSTEM_TASK_RESPONSE,
                                args->task_id);

    free(args);
}

void send_get_acquisition_value_task_response(GetAcquisitionValueArgs* args){
    GetAcquisitionValueTaskResponse get_acquisition_value_task_response = GET_ACQUISITION_VALUE_TASK_RESPONSE__INIT;
    get_acquisition_value_task_response.xia_status = args->xia_status;
    get_acquisition_value_task_response.other_err = args->other_err;
    get_acquisition_value_task_response.return_value = args->value;

    serialize_and_send_response((ProtobufCMessage*)&get_acquisition_value_task_response,
                                RESPONSE__RESPONSE_GET_ACQUISITION_VALUE_TASK_RESPONSE,
                                args->task_id);
    
    if (args->name != NULL) {
        free(args->name);  // Only free if _strdup succeeded
    }
    free(args);
}

void send_set_acquisition_value_task_response(SetAcquisitionValueArgs* args){
    SetAcquisitionValueTaskResponse set_acquisition_value_task_response = SET_ACQUISITION_VALUE_TASK_RESPONSE__INIT;
    set_acquisition_value_task_response.xia_status = args->xia_status;
    set_acquisition_value_task_response.other_err = args->other_err;
    set_acquisition_value_task_response.return_value = args->value;

    serialize_and_send_response((ProtobufCMessage*)&set_acquisition_value_task_response,
                                RESPONSE__RESPONSE_SET_ACQUISITION_VALUE_TASK_RESPONSE,
                                args->task_id);
    
    free(args->name);
    free(args);
}

void send_get_parameter_value_task_response(GetParameterValueArgs* args){
    GetParameterValueTaskResponse get_parameter_value_task_response = GET_PARAMETER_VALUE_TASK_RESPONSE__INIT;
    get_parameter_value_task_response.xia_status = args->xia_status;
    get_parameter_value_task_response.other_err = args->other_err;
    get_parameter_value_task_response.return_value = args->value;

    serialize_and_send_response((ProtobufCMessage*)&get_parameter_value_task_response,
                                RESPONSE__RESPONSE_GET_PARAMETER_VALUE_TASK_RESPONSE,
                                args->task_id);
    
    free(args->name);
    free(args);
}

void send_set_parameter_value_task_response(SetParameterValueArgs* args){
    SetParameterValueTaskResponse set_parameter_value_task_response = SET_PARAMETER_VALUE_TASK_RESPONSE__INIT;
    set_parameter_value_task_response.xia_status = args->xia_status;
    set_parameter_value_task_response.other_err = args->other_err;
    set_parameter_value_task_response.return_value = args->value;

    serialize_and_send_response((ProtobufCMessage*)&set_parameter_value_task_response,
                                RESPONSE__RESPONSE_SET_PARAMETER_VALUE_TASK_RESPONSE,
                                args->task_id);
    
    free(args->name);
    free(args);
}

void send_adjust_offset_task_response(AdjustOffsetArgs* args) {
    AdjustOffsetTaskResponse response = ADJUST_OFFSET_TASK_RESPONSE__INIT;
    response.xia_status = args->xia_status;
    response.other_err = args->other_err;

    serialize_and_send_response((ProtobufCMessage*)&response,
                                RESPONSE__RESPONSE_ADJUST_OFFSET_TASK_RESPONSE, 
                                args->task_id);
    
    free(args);
}

void send_trace_task_response(TraceTaskArgs* args) {

    TraceTaskResponse response = TRACE_TASK_RESPONSE__INIT;
    response.num_channels = args->num_channels;
    response.trace_length = args->trace_length;
    response.elapsed_time = args->elapsed_time;
    response.timestamp = args->timestamp;
    response.xia_status = args->xia_status;
    response.other_err = args->other_err;
    
    if(args->traces != NULL){
        // Allocating memory for repeated Trace message
        response.n_trace = args->num_channels;
        response.trace = (Trace **)malloc(response.n_trace * sizeof(Trace *));
        for (size_t i = 0; i < response.n_trace; i++) {
            response.trace[i] = (Trace *)malloc(sizeof(Trace));
            trace__init(response.trace[i]);
            response.trace[i]->n_trace_data = args->trace_length;
            response.trace[i]->trace_data = (uint64_t *)malloc(args->trace_length * sizeof(uint64_t));
            for (int j = 0; j < args->trace_length; j++) {
                response.trace[i]->trace_data[j] = args->traces[i][j];
            }
        }
    }

    serialize_and_send_response((ProtobufCMessage*)&response,
                                RESPONSE__RESPONSE_TRACE_TASK_RESPONSE, 
                                args->task_id);


    // Free allocated memory for response.trace
    if(response.trace != NULL){
        for (size_t i = 0; i < response.n_trace; i++) {
            free(response.trace[i]->trace_data);
            free(response.trace[i]);
        }
        free(response.trace);
    }

    // Free allocated memory for args
    free(args->timestamp);
    if(args->traces != NULL){
        for (int i = 0; i < args->num_channels; i++) {
            free(args->traces[i]);
        }
        free(args->traces);
    }
    free(args);
}

void send_listmode_start_task_response(ListmodeStartTaskArgs* args){
    ListmodeStartTaskResponse listmode_start_task_response = LISTMODE_START_TASK_RESPONSE__INIT;
    listmode_start_task_response.xia_status = args->xia_status;
    listmode_start_task_response.other_err = args->other_err;

    serialize_and_send_response((ProtobufCMessage*)&listmode_start_task_response,
                                RESPONSE__RESPONSE_LISTMODE_START_TASK_RESPONSE, 
                                args->task_id);
    
    free(args);
}

void send_listmode_stop_task_response(ListmodeStopTaskArgs* args){
    ListmodeStopTaskResponse listmode_stop_task_response = LISTMODE_STOP_TASK_RESPONSE__INIT;
    listmode_stop_task_response.xia_status = args->xia_status;
    listmode_stop_task_response.other_err = args->other_err;

    serialize_and_send_response((ProtobufCMessage*)&listmode_stop_task_response,
                                RESPONSE__RESPONSE_LISTMODE_STOP_TASK_RESPONSE, 
                                args->task_id);
    
    free(args);
}

/* Function to encode and send AnalogGainCalibrateTaskResponse */
void send_analog_gain_calibrate_task_response(AnalogGainCalibrateArgs* args) {
    AnalogGainCalibrateTaskResponse analog_gain_calibrate_task_response = ANALOG_GAIN_CALIBRATE_TASK_RESPONSE__INIT;
    analog_gain_calibrate_task_response.xia_status = args->xia_status;
    analog_gain_calibrate_task_response.other_err = args->other_err;

    serialize_and_send_response((ProtobufCMessage*)&analog_gain_calibrate_task_response,
                                RESPONSE__RESPONSE_ANALOG_GAIN_CALIBRATE_TASK_RESPONSE,
                                args->task_id);

    // unique to each task
    free(args);
}

void send_disable_channel_task_response(DisableChannelArgs* args){
    DisableChannelTaskResponse disable_channel_task_response = DISABLE_CHANNEL_TASK_RESPONSE__INIT;
    disable_channel_task_response.xia_status = args->xia_status;
    disable_channel_task_response.other_err = args->other_err;

    serialize_and_send_response((ProtobufCMessage*)&disable_channel_task_response,
                                RESPONSE__RESPONSE_DISABLE_CHANNEL_TASK_RESPONSE, 
                                args->task_id);
    
    free(args);
}

void send_bias_scan_task_response(BiasScanTaskArgs* args) {

    BiasScanTaskResponse response = BIAS_SCAN_TASK_RESPONSE__INIT;
    response.num_channels = args->num_channels;
    response.scan_length = args->scan_length;
    response.noise_length = args->noise_length;
    response.timestamp = args->timestamp;
    response.xia_status = args->xia_status;
    response.other_err = args->other_err;
    
    if(args->scans != NULL){
        response.n_scans = args->num_channels;
        response.scans = (Scan **)malloc(response.n_scans * sizeof(Scan *));
        for (size_t i = 0; i < response.n_scans; i++) {
            response.scans[i] = (Scan *)malloc(sizeof(Scan));
            scan__init(response.scans[i]);
            response.scans[i]->n_scan_data = args->scan_length;
            response.scans[i]->scan_data = (uint64_t *)malloc(args->scan_length * sizeof(uint64_t));
            for (unsigned long j = 0; j < args->scan_length; j++) {
                response.scans[i]->scan_data[j] = args->scans[i][j];
            }
        }
    }

    if(args->noise != NULL){
        response.n_noise = args->num_channels;
        response.noise = (Noise **)malloc(response.n_noise * sizeof(Noise *));
        for (size_t i = 0; i < response.n_noise; i++) {
            response.noise[i] = (Noise *)malloc(sizeof(Noise));
            noise__init(response.noise[i]);
            response.noise[i]->n_noise_data = args->noise_length;
            response.noise[i]->noise_data = (uint64_t *)malloc(args->noise_length * sizeof(uint64_t));
            for (unsigned long j = 0; j < args->noise_length; j++) {
                response.noise[i]->noise_data[j] = args->noise[i][j];
            }
        }
    }

    serialize_and_send_response((ProtobufCMessage*)&response,
                                RESPONSE__RESPONSE_BIAS_SCAN_TASK_RESPONSE, 
                                args->task_id);


    if(response.scans != NULL){
        for (size_t i = 0; i < response.n_scans; i++) {
            free(response.scans[i]->scan_data);
            free(response.scans[i]);
        }
        free(response.scans);
    }

    if(response.noise != NULL){
        for (size_t i = 0; i < response.n_noise; i++) {
            free(response.noise[i]->noise_data);
            free(response.noise[i]);
        }
        free(response.noise);
    }

    free(args->timestamp);
    if(args->scans != NULL){
        for (int i = 0; i < args->num_channels; i++) {
            free(args->scans[i]);
        }
        free(args->scans);
    }

    if(args->noise != NULL){
        for (int i = 0; i < args->num_channels; i++) {
            free(args->noise[i]);
        }
        free(args->noise);
    }
    free(args);
}

void send_save_system_task_response(SaveSystemArgs* args){
    SaveSystemTaskResponse save_system_task_response = SAVE_SYSTEM_TASK_RESPONSE__INIT;
    save_system_task_response.xia_status = args->xia_status;
    save_system_task_response.other_err = args->other_err;

    serialize_and_send_response((ProtobufCMessage*)&save_system_task_response,
                                RESPONSE__RESPONSE_SAVE_SYSTEM_TASK_RESPONSE, 
                                args->task_id);
    
    // unique to each task
    free(args->filepath);
    DeleteCriticalSection(&args->cs);
    free(args);
}


/* process responses
*/
void process_response(TaskWrapper *task_wrapper) {
    if (task_wrapper == NULL || task_wrapper->args == NULL) {
        fprintf(stderr, "<process_response>: Error: task_wrapper or args is NULL\n");
        return;
    }

    TaskType type = task_wrapper->type;  // Read the type field
    timestamped_printf("<process_response>: sending response for: %s\n", getTaskTypeName(type));

    switch (type) {
        case TASK_TYPE_TEST:
            send_test_task_response((TestTaskArgs *)task_wrapper->args);
            break;
        case TASK_TYPE_INIT_HANDEL:
            send_init_handel_task_response((InitHandelTaskArgs *)task_wrapper->args);
            break;
        case TASK_TYPE_GET_ACQUISITION_VALUE:
            send_get_acquisition_value_task_response((GetAcquisitionValueArgs*)task_wrapper->args);
            break;
        case TASK_TYPE_SET_ACQUISITION_VALUE:
            send_set_acquisition_value_task_response((SetAcquisitionValueArgs*)task_wrapper->args);
            break;
        case TASK_TYPE_START_SYSTEM:
            send_start_system_task_response((StartSystemArgs*)task_wrapper->args);
            break;
        case TASK_TYPE_GET_PARAMETER_VALUE:
            send_get_parameter_value_task_response((GetParameterValueArgs*)task_wrapper->args);
            break;
        case TASK_TYPE_SET_PARAMETER_VALUE:
            send_set_parameter_value_task_response((SetParameterValueArgs*)task_wrapper->args);
            break;
        case TASK_TYPE_ADJUST_OFFSET:
            send_adjust_offset_task_response((AdjustOffsetArgs *)task_wrapper->args);
            break;
        case TASK_TYPE_TRACE:
            send_trace_task_response((TraceTaskArgs *)task_wrapper->args);
            break;
        case TASK_TYPE_LISTMODE_START:
            send_listmode_start_task_response((ListmodeStartTaskArgs *)task_wrapper->args);
            break;    
        case TASK_TYPE_LISTMODE_STOP:
            send_listmode_stop_task_response((ListmodeStopTaskArgs *)task_wrapper->args);
            break; 
        case TASK_TYPE_ANALOG_GAIN_CALIBRATE:
            send_analog_gain_calibrate_task_response((AnalogGainCalibrateArgs *)task_wrapper->args);
            break;
        case TASK_TYPE_DISABLE_CHANNEL:
            send_disable_channel_task_response((DisableChannelArgs *)task_wrapper->args);
            break;
        case TASK_TYPE_BIAS_SCAN:
            send_bias_scan_task_response((BiasScanTaskArgs *)task_wrapper->args);
            break;
        case TASK_TYPE_SAVE_SYSTEM:
            send_save_system_task_response((SaveSystemArgs *)task_wrapper->args);
            break;   
        default:
            timestamped_printf("<process_response>: Unknown task_argument type\n");
            break;
    }
}

void serialize_and_send_response(ProtobufCMessage *inner_message, Response__ResponseCase response_case, int id) {
    // Get the packed size of the inner message
    size_t inner_len = protobuf_c_message_get_packed_size(inner_message);

    // Allocate buffer for the inner message
    uint8_t *inner_buffer = (uint8_t *)malloc(inner_len);
    if (!inner_buffer) {
        fprintf(stderr, "Failed to allocate memory for inner response buffer\n");
        return;
    }

    // Pack the inner message
    protobuf_c_message_pack(inner_message, inner_buffer);

    // Initialize the outer response message (Response)
    Response response = RESPONSE__INIT;
    response.response_case = response_case;
    response.id = id;

    // Assign the inner message to the correct field in the outer response
    switch (response_case) {
        case RESPONSE__RESPONSE_TEST_TASK_RESPONSE:
            response.test_task_response = (TestTaskResponse *)inner_message;
            break;
        case RESPONSE__RESPONSE_INIT_HANDEL_TASK_RESPONSE:
            response.init_handel_task_response = (InitHandelTaskResponse *)inner_message;
            break;
        case RESPONSE__RESPONSE_START_SYSTEM_TASK_RESPONSE:
            response.start_system_task_response = (StartSystemTaskResponse*) inner_message;
            break;    
        case RESPONSE__RESPONSE_GET_ACQUISITION_VALUE_TASK_RESPONSE:
            response.get_acquisition_value_task_response = (GetAcquisitionValueTaskResponse*) inner_message;
            break;
        case RESPONSE__RESPONSE_SET_ACQUISITION_VALUE_TASK_RESPONSE:
            response.set_acquisition_value_task_response = (SetAcquisitionValueTaskResponse*) inner_message;
            break;
        case RESPONSE__RESPONSE_GET_PARAMETER_VALUE_TASK_RESPONSE:
            response.get_parameter_value_task_response = (GetParameterValueTaskResponse*) inner_message;
            break;
        case RESPONSE__RESPONSE_SET_PARAMETER_VALUE_TASK_RESPONSE:
            response.set_parameter_value_task_response = (SetParameterValueTaskResponse*) inner_message;
            break;
        case RESPONSE__RESPONSE_ADJUST_OFFSET_TASK_RESPONSE:
            response.adjust_offset_task_response = (AdjustOffsetTaskResponse *)inner_message;
            break;
        case RESPONSE__RESPONSE_TRACE_TASK_RESPONSE:
            response.trace_task_response = (TraceTaskResponse *)inner_message;
            break;
        case RESPONSE__RESPONSE_LISTMODE_START_TASK_RESPONSE:
            response.listmode_start_task_response = (ListmodeStartTaskResponse *)inner_message;
            break;
        case RESPONSE__RESPONSE_LISTMODE_STOP_TASK_RESPONSE:
            response.listmode_stop_task_response = (ListmodeStopTaskResponse *)inner_message;
            break; 
        case RESPONSE__RESPONSE_ANALOG_GAIN_CALIBRATE_TASK_RESPONSE:
            response.analog_gain_calibrate_task_response = (AnalogGainCalibrateTaskResponse *)inner_message;
            break;    
        case RESPONSE__RESPONSE_DISABLE_CHANNEL_TASK_RESPONSE:
            response.disable_channel_task_response = (DisableChannelTaskResponse *)inner_message;
            break;   
        case RESPONSE__RESPONSE_BIAS_SCAN_TASK_RESPONSE:
            response.bias_scan_task_response = (BiasScanTaskResponse *)inner_message;
            break;
        case RESPONSE__RESPONSE_SAVE_SYSTEM_TASK_RESPONSE:
            response.save_system_task_response = (SaveSystemTaskResponse *)inner_message;
            break;
        case RESPONSE__RESPONSE_MEMORY_ERROR_RESPONSE:
            response.memory_error_response = (MemoryErrorResponse *)inner_message;
            break;
        default:
            fprintf(stderr, "Unknown response case\n");
            free(inner_buffer);
            return;
    }

    // Get the packed size of the outer message
    size_t outer_len = protobuf_c_message_get_packed_size((ProtobufCMessage*)&response);

    // Allocate buffer for the outer message
    uint8_t *outer_buffer = (uint8_t *)malloc(outer_len);
    if (!outer_buffer) {
        fprintf(stderr, "Failed to allocate memory for outer response buffer\n");
        free(inner_buffer);
        return;
    }

    // Pack the outer message
    protobuf_c_message_pack((ProtobufCMessage*)&response, outer_buffer);

    // Print the packed message in hexadecimal format
    timestamped_printf("<serialize_and_send_response>: send data (hex): ");
    log_out_hex(outer_buffer, outer_len);

    // Queue the packed message (assuming queue_pipe_write handles the buffer correctly)
    queue_pipe_write(outer_buffer, outer_len);

    // Free the allocated buffers
    free(inner_buffer);
    free(outer_buffer);
}