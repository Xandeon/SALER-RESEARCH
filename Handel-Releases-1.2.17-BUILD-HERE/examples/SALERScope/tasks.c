

#include <stdio.h>
#include <stdlib.h>
#include "tasks.h"
#include "handel_api_queue.h"
#include "listmode_threads.h"

// XIA Libraries
#include "handel.h"
#include "handel_errors.h"
#include "handel_generic.h"
#include "md_generic.h" 


#include "color_console.h"  // Custom library for changing console output colors
#include "error_messager.h" // Custom error message library
#include "timestamp_print.h"

//Global variables to validate if system is initialized, started, and other
int sys_init = 0;
int sys_start = 0;

// helper function to get string for task type

const char* TaskTypeNames[] = {
    "TASK_TYPE_TEST",
    "TASK_TYPE_INIT_HANDEL",
    "TASK_TYPE_START_SYSTEM",
    "TASK_TYPE_GET_ACQUISITION_VALUE",
    "TASK_TYPE_SET_ACQUISITION_VALUE",
    "TASK_TYPE_GET_PARAMETER_VALUE",
    "TASK_TYPE_SET_PARAMETER_VALUE",
    "TASK_TYPE_ADJUST_OFFSET",
    "TASK_TYPE_TRACE",
    "TASK_TYPE_LISTMODE_START",
    "TASK_TYPE_LISTMODE_STOP",
    "TASK_TYPE_LISTMODE_GET_BUFFER_STATUS",
    "TASK_TYPE_LISTMODE_START_INTERNAL",
    "TASK_TYPE_LISTMODE_GET_RUNSTATE",
    "TASK_TYPE_LISTMODE_STOP_INTERNAL",
    "TASK_TYPE_LISTMODE_READ_BUFFER",
    "TASK_TYPE_ANALOG_GAIN_CALIBRATE",
    "TASK_TYPE_LISTMODE_GET_STATUS",
    "TASK_TYPE_DISABLE_CHANNEL",
    "TASK_TYPE_BIAS_SCAN",
    "TASK_TYPE_SAVE_SYSTEM",
    // Add other task types as needed
};

const char* getTaskTypeName(TaskType type) {
    if (type >= 0 && type < TASK_TYPE_COUNT) {
        return TaskTypeNames[type];
    } else {
        return "UNKNOWN_TASK_TYPE";
    }
}

// ---------------------------------------- Test Task ------------------------------------

/* recieves, views, and sends back a string provided from frontend
*/
void test_task(void* arg) {
    if (arg == NULL) {
        timestamped_printf("Error: arg is NULL in test_task\n");
        return;
    }

    TestTaskArgs* args = (TestTaskArgs*)arg;
    timestamped_printf("<test_task>: python user provided string: %s\n", args->user_string);

}

// --------------------------------------- Initialization -------------------------------

/*  helper function to init_hardware_task

    -Loads ini file
    -checks if the filepath is valid, and has read access
    - "ini" must be freed outside of this function to avoid memory 
*/ 
char* loadIniFile(const char *filePath) {
    if (GetFileAttributes(filePath) != INVALID_FILE_ATTRIBUTES) {
        timestamped_printf("%s is a valid file path and can be accessed.\n", filePath);
    } else {
        timestamped_printf("%s is not a valid file path or you don't have permission to access it.\n", filePath);
        return NULL;
    }

    size_t iniPathLen = strlen(filePath);
    char *ini = (char *)malloc(iniPathLen + 1); 
    if (ini == NULL) {
        timestamped_printf("Memory allocation failed for configuration file path.\n");
        return NULL;
    }
    strcpy(ini, filePath);

    return ini;
}

/* Sets up logging & Initializes system with given file path
*/
void init_handel_task(void* arg){
    
    if(arg == NULL){timestamped_printf("<init_handel_task>: arg is NULL\n"); return;}
    InitHandelTaskArgs* args = (InitHandelTaskArgs*) arg;

    char* ini = loadIniFile(args->filePath);
    int status = 0;
    if(ini != NULL){
        
        // set up logging filepath
        char logging_path[256];
        char* timestamp = get_timestamp();
        sprintf(logging_path, "%s%s.log", HANDEL_LOG_PATH, timestamp);
        free(timestamp);

        timestamped_printf("<init_handel_task>: Setting the Handel log output: %s\n", logging_path);
        if((status = CHECK_ERROR(xiaSetLogLevel(HANDEL_LOG_LEVEL))) != XIA_SUCCESS){goto xia_error;}        
        if((status = CHECK_ERROR(xiaSetLogOutput(logging_path))) != XIA_SUCCESS){goto xia_error;}   // start logging 
        
        timestamped_printf("<init_handel_task>: Initializing the system\n");
        if((status = CHECK_ERROR(xiaInit(ini))) != XIA_SUCCESS){goto xia_error;}                    // init handel

        timestamped_printf("<init_handel_task>: Initialization Successful\n");                      // success
    } else {
        args->other_err = 1; 
        args->xia_status = status;
        goto cleanup;
    }

    sys_init = 1; // set the init setting

    goto cleanup; // jump over xia_error

xia_error:
    timestamped_printf("<init_handel_task>: XIA error occured, status=%d\n", status);
    args->other_err = 0;
    args->xia_status = status;
    
cleanup:
    free(ini);

    return;
}

// start system ---------------------------------------
void start_system_task(void* arg){
    if(arg==NULL){timestamped_printf("<system_start_task>: arg is NULL\n"); return;}
    StartSystemArgs* args = (StartSystemArgs*) arg;

    if(!sys_init){
        timestamped_printf("<start_system_task>: System has not been initialized\n");
        goto other_err;
    }

    int status = 0;
    CHECK_ERROR((status = xiaStartSystem()));
    args->xia_status = status;

    if(status==XIA_SUCCESS){
        sys_start = 1; // set the system start bit
    }

    goto done;
other_err:
    args->other_err = 1;
done:
    return;
}

// -------------------------------------------------------------------------------------------------------------

GetAcquisitionValueArgs* INIT__GetAcquisitionValueArgs(void){
    // does not init user values, just creates an emptry struct

    GetAcquisitionValueArgs* args = (GetAcquisitionValueArgs*)malloc(sizeof(GetAcquisitionValueArgs));
    if(args == NULL){
        timestamped_printf("<INIT__GetAcquisitionValueArgs>: Error allocating memory for args struct");
        return NULL;
    }
    // operation vars
    args->type = TASK_TYPE_GET_ACQUISITION_VALUE;
    args->route = TASK_ROUTE_SEND_RESPONSE;
    args->task_id = 0;  // <--- NEEDS TO BE SET IN TASK CREATION AFTER INIT
    args->detChan = 0;  // <--- ^^
    
    // return vars
    args->value = 0.0;
    args->xia_status = 0;
    args->other_err = 0;
    args->name = NULL;    // <--- NEEDS TO BE ALLOCATED AFTER INIT  

    return args;
}

/* gets an acquisition value for a specific detchan
*/
void get_acquisition_value_task(void* arg){

    //setup args so it exists
    if(arg == NULL || 1){   //tempory test to force this route
        timestamped_printf("<get_acquisition_value_task>: arg is NULL\n"); 

        GetAcquisitionValueArgs* args = INIT__GetAcquisitionValueArgs(); // init a new struct, 
        arg = (void*) args; // reset the pointer for the return in arg struct

        // no need to malloc any struct internal vars here as this is an error state

        // todo need way to get task id here without crazy amount of rewrite

        goto other_err;
    }
    GetAcquisitionValueArgs* args = (GetAcquisitionValueArgs*) arg;

    //validate system state
    if (!sys_init || !sys_start){
        timestamped_printf("<get_acquisition_value_task>: system has not been initialized and started\n");
        goto other_err;
    }

    int status = 0;
    CHECK_ERROR(status = xiaGetAcquisitionValues(args->detChan, args->name, &(args->value)));
    args->xia_status = status;

    goto done;
other_err:
    args->other_err = 1;
done:
    return;
}

void set_acquisition_value_task(void* arg){
    
    if(arg==NULL){
        timestamped_printf("<set_acquisition_value_task>: arg is null\n");
        goto other_err;
    }
    SetAcquisitionValueArgs* args = (SetAcquisitionValueArgs*) arg;

    //validate system state
    if (!sys_init || !sys_start){
        timestamped_printf("<set_acquisition_value_task>: system has not been initialized and started\n");
        goto other_err;
    }

    int status = 0;
    CHECK_ERROR((status = xiaSetAcquisitionValues(args->detChan, args->name, &(args->value))));
    args->xia_status = status;

   goto done;
other_err:
    args->other_err = 1;
done:
    return; 
}

void get_parameter_value_task(void* arg){
    if(arg==NULL){
        timestamped_printf("<get_parameter_value_task>: arg is null\n");
        goto other_err;
    }
    GetParameterValueArgs* args = (GetParameterValueArgs*) arg;

    //validate system state
    if (!sys_init || !sys_start){
        timestamped_printf("<get_parameter_value_task>: system has not been initialized and started\n");
        goto other_err;
    }

    int status = 0;
    CHECK_ERROR((status = xiaGetParameter(args->detChan, args->name, &(args->value))));
    args->xia_status = status;

    goto done;
other_err:
    args->other_err = 1;
done:
    return;
}

void set_parameter_value_task(void* arg){
    if(arg==NULL){
        timestamped_printf("<set_parameter_value_task>: arg is null\n");
        goto other_err;
    }
    SetParameterValueArgs* args = (SetParameterValueArgs*) arg;

    //validate system state
    if (!sys_init || !sys_start){
        timestamped_printf("<set_parameter_value_task>: system has not been initialized and started\n");
        goto other_err;
    }

    timestamped_printf("<set_parameter_value_task>: Setting parameter %s to %u\n", args->name, args->value);

    int status = 0;
    CHECK_ERROR((status = xiaSetParameter(args->detChan, args->name, args->value)));
    args->xia_status = status;
    

    goto done;
other_err:
    args->other_err = 1;
done:
    return;
}

void adjust_offset_task(void* arg){
    if(arg==NULL){
        timestamped_printf("<adjust_offset_task>: arg is null\n");
        goto other_err;
    }
    AdjustOffsetArgs* args = (AdjustOffsetArgs*) arg;

    //validate system state
    if (!sys_init || !sys_start){
        timestamped_printf("<adjust_offset_task>: system has not been initialized and started\n");
        goto other_err;
    }

    int status = 0;
    int ignored = 0;
    unsigned long run_active = 10;

    timestamped_printf("<adjust_offset_task>: Adjusting Offest to %.2f\n", args->offset);

    //todo this needs to loop over modules

    if((status = CHECK_ERROR(xiaDoSpecialRun(0, "adjust_offsets", &(args->offset)))) != XIA_SUCCESS){
        timestamped_printf("<adjust_offset_task>: There was an issue adjusting the ADC offset in xiaDoSpecialRun.\n");
        goto xia_err;
    }
    
    while(run_active != 0){
        if((status = CHECK_ERROR(xiaGetRunData(0, "run_active", &run_active))) != XIA_SUCCESS){
            goto xia_err;
        }
    } 

    if((status = CHECK_ERROR(xiaBoardOperation(0, "apply", (void *)&ignored))) != XIA_SUCCESS){
        goto xia_err;
    }

    return;
xia_err:
    args->xia_status = status;
    return;
other_err:
    args->other_err = 1;
    return;
}

// todo implement validate_name helper function
// todo implement detchan helper
// todo implement value min/max validator (range validator)
// implement parameter name validator 

void analog_gain_calibrate_task(void* arg){

    AnalogGainCalibrateArgs* args = (AnalogGainCalibrateArgs*) arg;
    
    int status = 0;
    if(CHECK_ERROR(status = xiaGainOperation(args->detChan, "scale_digital_gain", (void*)&(args->scale_factor)) != XIA_SUCCESS)){
        timestamped_printf("<analog_gain_calibrate_task>: There was an issue calibrating the analog gain\n");
        args->xia_status = status;
    }

    return;
}

void disable_channel_task(void* arg){

    DisableChannelArgs* args = (DisableChannelArgs*) arg;
    
    timestamped_printf("<disable_channel_task>: Attempting to disable channel: %d\n", args->detChan);

    display_all_channel_enable_settings();

    // select the correct bank
    int module = args->detChan / 32;
    int bank = 0;
    int detChan = args->detChan - module*32; // normalize to one card range
    if (detChan >= 0 && detChan < 32) {
        bank = detChan / 8; // want int
    } else {
        timestamped_printf("<disable_channel_task>: Specified detChan: %d, is out of range 0-31 (for bank selection on individual module)\n", detChan);
        args->other_err = 1;
        return;
    }   

    char bank_name[13] = "";
    sprintf(bank_name, "BANK%dCHANENA", bank);

    timestamped_printf("<disable_channel_task>: Toggling channel %d, in bank: %s, on module: %d\n", args->detChan, bank_name, module);

    unsigned long mask = ~(1 << detChan >> (bank * 8)); // creates a mask of all 1's and one zero
    unsigned long current_setting = 0;
    int status = 0;

    if(CHECK_ERROR(status = xiaGetParameter(args->detChan, bank_name, (void*)&current_setting)) != XIA_SUCCESS){
        args->xia_status = status;
        return;
    }

    unsigned long new_setting = current_setting & mask; // apply the mask

    if(CHECK_ERROR(status = xiaSetParameter(args->detChan, bank_name, new_setting)) != XIA_SUCCESS){
        args->xia_status = status;
        return;
    }

    timestamped_printf("<disable_channel_task>: Success disabling channel: %d\n", args->detChan);
    display_all_channel_enable_settings();
    

}


/* displays which channels are currently enabled or disabled
*/
int display_all_channel_enable_settings(){

    EnterCriticalSection(&long_print_cs);
    
    printf("Current channel enable bits: \n");

    unsigned int num_modules;
    if(CHECK_ERROR(xiaGetNumModules(&num_modules)) != XIA_SUCCESS){return 1;}

    char bank_name[13] = "";
    unsigned short BANKnCHANENA = 0;

    for(unsigned int j = 0; j < num_modules; j++){
        printf("Module %d:\n", j);
        for(unsigned int i = 0; i < 4; i++){
            sprintf(bank_name, "BANK%dCHANENA", i);
            if(CHECK_ERROR(xiaGetParameter(j*32, bank_name, &BANKnCHANENA))!= XIA_SUCCESS){return 1;}
            printf("chan %-*d - %-*d  : ", 3, ((i+1)*8)-1 + (32*j), 3, i*8 + (32*j));
            printf(" 0x%-*x ", 4, BANKnCHANENA);
            printBinary(BANKnCHANENA, 8);
            printf("\n");
        }
        printf("\n");
    }

    LeaveCriticalSection(&long_print_cs);

    return 0;
}

/* prints out a binary number with specified number of bits */
void printBinary(unsigned long num, int num_bits) {
    int bits_printed = 0;

    // Print leading zeros if necessary
    for (int i = num_bits - 1; i > 0; i--) {
        if ((num >> i) & 1) {
            break;
        }
        printf("0");
        bits_printed++;
    }

    // Print the remaining bits
    for (int i = bits_printed; i < num_bits; i++) {
        int bit = (num >> (num_bits - 1 - i)) & 1;
        
        if(bit){
            setConsoleColor(CMD_COLOR_BLUE);
        }else{
            setConsoleColor(CMD_COLOR_RED);
        }
        printf("%d", bit);
    }
    setConsoleColor(CMD_COLOR_RESET);

}

// ---------------------------------------- TRACES -------------------------------------------

// todo, this is temporary as triggering needs to be disableable
/* Helper function to trace task that sets defaults for trace triggering to work
*/
int set_trigger_defaults(int detChan){

    timestamped_printf("<set_trigger_defaults>: Initializing Trigger Defaults\n");

    int status = 0;
    if((status = CHECK_ERROR(xiaSetParameter(detChan, "TRACEMODE", 0))) != XIA_SUCCESS){return status;}
    if((status = CHECK_ERROR(xiaSetParameter(detChan, "TRACENUM", 4))) != XIA_SUCCESS){return status;}
    if((status = CHECK_ERROR(xiaSetParameter(detChan, "TRACETRIG", 1))) != XIA_SUCCESS){return status;}
    if((status = CHECK_ERROR(xiaSetParameter(detChan, "TRACETYPE", 0))) != XIA_SUCCESS){return status;}   // trace type like 'adc_trace' or 'scaled_energy'
    if((status = CHECK_ERROR(xiaSetParameter(detChan, "TRACEWAIT", 4))) != XIA_SUCCESS){return status;}   // not a clue what this does but it works
    //if((status = CHECK_ERROR(xiaSetParameter(detChan, "TRIGENA", 1))) != XIA_SUCCESS){return status;}     // Trigger enable, seems like it should be tied to trace_trigger_enable
    if((status = CHECK_ERROR(xiaSetParameter(detChan, "TRIGGERS", 0))) != XIA_SUCCESS){return status;} 

    return XIA_SUCCESS;
}

/* Helper function to trace_task     
    Assumes correct settings outside, Assumes output will be read immediately after calling
*/
int trace(int detChan, const double* info){

    double overwrite_info[2];
    overwrite_info[0] = info[0];
    overwrite_info[1] = info[1];
    int status = 0;
    status = CHECK_ERROR(xiaDoSpecialRun(detChan, "adc_trace", &overwrite_info));
    return status;

}

/* Captures a trace on all channels simultaneously
*/
void trace_task(void* arg){
    unsigned long** traces = NULL; 

    if(arg==NULL){
        timestamped_printf("<trace_task>: arg is null\n");
        goto other_err;
    }
    TraceTaskArgs* args = (TraceTaskArgs*) arg;

    // validate initialization
    if (!sys_init || !sys_start){
        timestamped_printf("<trace_task>: system has not been initialized and started\n");
        goto other_err;
    }

    int status = 0;
    int num_channels = 32; 
    args->num_channels = num_channels;

    //get trace length
    unsigned short trace_len = 0;
    if((status = CHECK_ERROR(xiaGetParameter(args->detChan, "TRACELEN", &trace_len))) != XIA_SUCCESS){
        timestamped_printf("<trace_task>: There was an issue getting the trace length.\n");
        goto xia_err;
    }
    args->trace_length = trace_len;

    //Allocate memory for traces
    int i = 0;
    traces = (unsigned long **)malloc(num_channels * sizeof(unsigned long*));

    if(traces==NULL){
        timestamped_printf("Failed to allocate memory for traces\n"); 
        goto other_err;
    }; 

    for(i = 0; i < num_channels; i++){
        traces[i] = (unsigned long *)malloc(trace_len * sizeof(unsigned long)); 
        if(traces[i]==NULL){
            timestamped_printf("Failed to allocate memory for traces\n"); 
            goto other_err;
        }
    }

    //set the trigger defaults
    set_trigger_defaults(0);

    //set up timing variables
    LARGE_INTEGER start_time;
    LARGE_INTEGER trace_time;
    LARGE_INTEGER memory_time;
    LARGE_INTEGER write_time;
    LARGE_INTEGER frequency;
    double elapsed = 0;
    double total_trace_time = 0;
    double total_memory_time = 0;
    double total_write_time = 0;
    char UTC_timestring[100] = "";
    QueryPerformanceFrequency(&frequency);
    
    //run the trace:
    
    //initialize info:
    double info[2] = {0.0, args->sampling_interval};

    QueryPerformanceCounter(&start_time);

    if((status = trace(args->detChan, info)) != XIA_SUCCESS){     
        timestamped_printf("<trace_task>: There was an issue in trace()\n");
        goto xia_err;
    }
    args->timestamp = get_timestamp();

    QueryPerformanceCounter(&trace_time);
    elapsed = (double) (trace_time.QuadPart - start_time.QuadPart) / frequency.QuadPart;
    total_trace_time += elapsed; 
    timestamped_printf("<trace_task>: Capture time: %.6f\n", elapsed);

    args->elapsed_time = elapsed;

    //put traces in memory
    for(int f = 0; f < num_channels; f++){
        if((status = CHECK_ERROR(xiaGetSpecialRunData(f, "adc_trace", (void *) traces[f]))) != XIA_SUCCESS){goto xia_err;}
    }

    args->traces = traces;

    return;
xia_err:
    args->xia_status = status;
    goto cleanup;
other_err:
    args->other_err = 1;
cleanup:
    if(traces != NULL){
        for (int j = 0; j < i; j++) { //frees only channels that have already been malloc'd to avoid undefined behavior
            free(traces[j]);
            traces[j] = NULL;
        }
        free(traces);
        traces = NULL;
    }
    return;
}

// ---------------------------------------- BIAS SCANS -----------------------------------------

void bias_scan_task(void*  arg){
    BiasScanTaskArgs* args = (BiasScanTaskArgs*) arg;
    
    // validate initialization
    if (!sys_init || !sys_start){
        timestamped_printf("<trace_task>: system has not been initialized and started\n");
        goto other_err;
    }
    
    int status = 0;
    args->num_channels = 32;
    args->timestamp = get_timestamp();
    unsigned long f = 0;
    unsigned long q = 0;

    // do the run 
    timestamped_printf("<bias_scan_task>: starting the bias scan\n");
    if(CHECK_ERROR(status = xiaDoSpecialRun(args->detChan, "begin_bias_scan", (void*)NULL)) != XIA_SUCCESS){
        timestamped_printf("<bias_scan_task>: There was an issue starting the bias scan\n");
        goto xia_err;
    }
    
    unsigned long run_active;
    while(run_active != 4){
        if(CHECK_ERROR(status = xiaGetRunData(args->detChan, "run_active", &run_active)) != XIA_SUCCESS){
            timestamped_printf("<bias_scan_task>: There was an issue getting the run_active setting\n");
            goto xia_err;
        }

        timestamped_printf("Running bias scan on module: %d\n", args->detChan / 32);

        Sleep(10);
    }
    
    timestamped_printf("<bias_scan_task>: stopping the bias scan\n");
    if(CHECK_ERROR(status = xiaDoSpecialRun(args->detChan, "end_bias_scan", (void*)NULL)) != XIA_SUCCESS){
        timestamped_printf("<bias_scan_task>: There was an issue stopping the bias scan\n");
        goto xia_err;
    }


    // read out the data --------
    timestamped_printf("<bias_scan_task>: Reading out the data\n");

    // bias scans: 
    unsigned long scan_length = 0;
    if(CHECK_ERROR(status = xiaGetSpecialRunData(args->detChan, "bias_scan_trace_length", &scan_length)) != XIA_SUCCESS){
        timestamped_printf("<bias_scan_task>: There was an issue getting the bias_scan_trace_length setting\n");
        goto xia_err;
    }
    args->scan_length = scan_length;

    timestamped_printf("<bias_scan_task>: allocating memory for scans of length: %lu\n", scan_length);

    args->scans = (unsigned long**)malloc(32 * sizeof(unsigned long*));
    if(args->scans == NULL){
        timestamped_printf("<bias_scan_task>: There was an issue allocating memory for the bias scan traces\n");
        goto other_err;
    }

    for(f = 0; f < args->num_channels; f++){

        //alloc
        args->scans[f] = (unsigned long*)malloc((args->scan_length) * sizeof(unsigned long));
        if(args->scans[f] == NULL){
            timestamped_printf("<bias_scan_task>: There was an issue allocating memory for the bias scan traces\n");
            goto other_err;
        }

        //get data
        if(CHECK_ERROR(status = xiaGetSpecialRunData(f, "bias_scan_trace", (args->scans[f]))) != XIA_SUCCESS){
            timestamped_printf("<bias_scan_task>: There was an issue getting bias scan trace %lu\n", f);
            goto xia_err;
        }
    }

    // noise traces
    if(CHECK_ERROR(status = xiaGetSpecialRunData(args->detChan, "bias_scan_noise_length", &(args->noise_length))) != XIA_SUCCESS){
        timestamped_printf("<bias_scan_task>: There was an issue getting the bias_scan_noise_length setting\n");
        goto xia_err;
    }

    args->noise = (unsigned long**)malloc(args->num_channels * sizeof(unsigned long*));
    if(args->noise == NULL){
        timestamped_printf("<bias_scan_task>: There was an issue allocating memory for the bias scan noise traces\n");
        goto other_err;
    }

    for(q = 0; q < args->num_channels; q++){

        //alloc
        args->noise[q] = (unsigned long*)malloc(args->noise_length * sizeof(unsigned long));
        if(args->noise[q] == NULL){
            timestamped_printf("<bias_scan_task>: There was an issue allocating memory for the bias scan noise traces\n");
            goto other_err;
        }

        //get data
        if(CHECK_ERROR(status = xiaGetSpecialRunData(q, "bias_scan_noise", (args->noise[q]))) != XIA_SUCCESS){
            timestamped_printf("<bias_scan_task>: There was an issue getting bias scan noise trace %lu\n", f);
            goto xia_err;
        }
    }

    return;
xia_err:
    args->xia_status = status;
    goto cleanup;
other_err:
    args->other_err = 1;
cleanup:   

    if(args->scans != NULL){
        for(unsigned long i = 0; i < f; i++){
            if(args->scans[i] != NULL){
                free(args->scans[i]);
            }
        }
        free(args->scans);
    }

    if(args->noise != NULL){
        for(unsigned long i = 0; i < q; i++){
            if(args->noise[i] != NULL){
                free(args->noise[i]);
            }
        }
        free(args->noise);
    }

    return;
}

// --------------------------------------- LISTMODE ---------------------------------------------

void listmode_start_task(void* arg){
    
    set_shutdown_flag(0); // reset if it was already run

    int status = 0;
    if(arg==NULL){
        timestamped_printf("<listmode_start_task>: arg is NULL");
        goto other_err;
    }
    ListmodeStartTaskArgs* args = (ListmodeStartTaskArgs*) arg;

    // validate initialization
    if (!sys_init || !sys_start){
        timestamped_printf("<listmode_start_task>: system has not been initialized and started\n");
        goto other_err;
    }

    //setup params
    ListmodeManagerThreadParams* params = (ListmodeManagerThreadParams*)malloc(sizeof(ListmodeManagerThreadParams));
    params->num_modules = args->num_modules;  
    if((params->folder_path = _strdup(args->folder_path)) == NULL){goto other_err;}

    // Create the manager thread and store thread params so thread can remove itself from process pool
    HANDLE managerThread = CreateThread(NULL, 0, ListmodeManagerThread, params, 0, NULL);
    params->thread_handle = managerThread; 

    if (managerThread == NULL) {
        timestamped_printf("<listmode_start_task>: Error creating manager thread: %d\n", GetLastError());
        goto other_err;
    }
    
    return;
xia_err:
    args->xia_status = status;
    goto cleanup;
other_err:
    args->other_err = 1;
cleanup:
    return;
}

void listmode_stop_task(void* arg){
    set_shutdown_flag(1);
}

void listmode_get_status_task(void* arg){

    ListmodeGetStatusArgs* args = (ListmodeGetStatusArgs*) arg;
    
    if(get_shutdown_flag_setting()){
        args->run_active = 0;
        return; // this will return the last valid status in case the status struct was freed
    }
    
    // Ensure the global status and its members are not NULL
    if (global_status == NULL || global_status->buffers_collected == NULL || global_status->buffers_per_second == NULL) {
        timestamped_printf("<listmode_get_status_task>: Global status or its fields are NULL\n");
        return;
    }

    // Allocate memory for buffers_collected and buffers_per_second, unlike othe handlers this needs to know the num_modules quantity
    if (args->buffers_collected == NULL) {
        args->buffers_collected = (int*) malloc(global_status->num_modules * sizeof(int));
        if (args->buffers_collected == NULL) {
            timestamped_printf("<listmode_get_status_task>: Failed to allocate memory for buffers_collected\n");
            return;
        }
    }

    if (args->buffers_per_second == NULL) {
        args->buffers_per_second = (double*) malloc(global_status->num_modules * sizeof(double));
        if (args->buffers_per_second == NULL) {
            timestamped_printf("<listmode_get_status_task>: Failed to allocate memory for buffers_per_second\n");
            free(args->buffers_collected);
            return;
        }
    }

    memcpy(args->buffers_collected, global_status->buffers_collected, global_status->num_modules * sizeof(int));
    memcpy(args->buffers_per_second, global_status->buffers_per_second, global_status->num_modules * sizeof(double));

    args->num_modules = global_status->num_modules;
    args->total_buffers = global_status->total_buffers;
    args->runtime = global_status->runtime;
    args->num_errors = global_status->num_errors;
    args->most_recent_err = global_status->most_recent_err;

}

// ------------------------ internal functions

// all internal functions are called from tasks which check if the system is on


void listmode_start_internal(void* arg){
    if(get_shutdown_flag_setting()){
        timestamped_printf("<listmode_start_internal>: Listmode has shutdown, clearing remaining tasks\n");
        return;
    }

    ListmodeStartInternalArgs* args = (ListmodeStartInternalArgs*) arg;

    int status=0;
    CHECK_ERROR(status = xiaStartRun(args->detChan, 1)); // 
    args->xia_status = status;

}

void listmode_stop_internal(void* arg){

    //don't want to exit this one if it is shutting down
    ListmodeStopInternalArgs* args = (ListmodeStopInternalArgs*) arg;
    
    timestamped_printf("<listmode_stop_internal>: Stopping the run for card %d\n", (int)(args->detChan / 32));



    int status = 0;
    CHECK_ERROR(status = xiaStopRun(args->detChan));
    args->xia_status = status;

}

void listmode_get_runstate(void* arg){
    if(get_shutdown_flag_setting()){
        timestamped_printf("<listmode_get_runstate>: Listmode has shutdown, clearing remaining tasks\n");
        return;
    }

    ListmodeGetRunstateArgs* args = (ListmodeGetRunstateArgs*) arg;

    int status = 0;
    CHECK_ERROR(status = xiaGetRunData(args->detChan, "run_active", &(args->runActive)));
    args->xia_status = status;

}

void listmode_get_buffer_status(void* arg){

    if(get_shutdown_flag_setting()){
        timestamped_printf("<listmode_get_buffer_status>: Listmode has shutdown, clearing remaining tasks\n");
        return;
    }

    ListmodeGetBufferStatusArgs* args;

    // This is a possible solution to args not being real. we just make a new arg on the spot, and then call it complete, setting
    // the other error field to some value to indicate this happened
     // Handle null pointer case
    if (arg == NULL) {
        timestamped_printf("<listmode_get_buffer_status>: arg is NULL\n");
        args = INIT__ListmodeGetBufferStatusArgs(-1);
        args->other_err = 5;
        return;
    } else {
        args = (ListmodeGetBufferStatusArgs*) arg;
    }

    char bufString[15];
    sprintf(bufString, "buffer_full_%c", args->buf);

    int status = 0;
    if(CHECK_ERROR(status = xiaGetRunData(args->detChan, bufString, (void*)&(args->isFull))) != XIA_SUCCESS){
        args->xia_status = status;
        return;
    }
    if(CHECK_ERROR(status = xiaGetRunData(args->detChan, "current_pixel", (void*)&(args->pixel))) != XIA_SUCCESS){
        args->xia_status = status;
        return;
    }
    
}

void listmode_read_buffer(void* arg){

    if(get_shutdown_flag_setting()){
        timestamped_printf("<listmode_read_buffer>: Listmode has shutdown, clearing remaining tasks\n");
        return;
    }
    ListmodeReadBufferArgs* args = (ListmodeReadBufferArgs*) arg;

    char bufString[100];

    int status = 0;
    //get the length of the buffer to read

    timestamped_printf("<listmode_read_buffer>: reading the buffer length\n");

    sprintf(bufString, "list_buffer_len_%c", args->buf);
    if(CHECK_ERROR(status = xiaGetRunData(args->detChan, bufString, (void *)&(args->bufferLen))) != XIA_SUCCESS){
        timestamped_printf("<listmode_read_buffer>: xia_error = %d\n", status);
        goto xia_error;
    }

    timestamped_printf("<listmode_read_buffer>: Buffer length: %lu, Allocating memory For buffer\n", args->bufferLen);
    
    args->buffer = (unsigned long*)malloc(args->bufferLen * sizeof(unsigned long));

    if (args->buffer == NULL) {
        timestamped_printf("<listmode_read_buffer>: Error allocating memory to read buffer %c, card %d\n", args->buf, (int)(args->detChan / 32));
        goto other_err;
    }

    timestamped_printf("<listmode_read_buffer>: allocation successful, reading the buffer\n");

    sprintf(bufString, "buffer_%c", args->buf);
    if(CHECK_ERROR(status = xiaGetRunData(args->detChan, bufString, (void *)args->buffer)) != XIA_SUCCESS){
        timestamped_printf("<listmode_read_buffer>: xia_error = %d\n", status);
        goto xia_error;
    }

    timestamped_printf("<listmode_read_buffer>: reading the buffer successful, notifying the board it is ready for new data\n");

    // ----------------------------------- DEBUG ---------------------------------
    char caller[100];
    sprintf(caller, "listmode_read_buffer(module_%d)", (int)(args->detChan / 32));
    PrintBufferHex((unsigned char*)args->buffer, args->bufferLen, caller);
    // ----------------------------------- DEBUG ---------------------------------

    //free the buffer for more data
    if(CHECK_ERROR(status = xiaBoardOperation(args->detChan, "buffer_done", (void*)&(args->buf))) != XIA_SUCCESS){
        timestamped_printf("<listmode_read_buffer>: xia_error = %d\n", status);
        goto xia_error;
    }

    timestamped_printf("<listmode_read_buffer>: Success notifying board for buffer %c, card %d\n", args->buf, (int)(args->detChan / 32));

    return;
xia_error:
    args->xia_status = status;
    goto cleanup;
other_err:
    args->other_err = 1;
cleanup:
    free(args->buffer);
    return;
}

// -------------------------------------------- Saving the configuration file -------------------------------------------------

void save_system_task(void* arg){

    if(arg == NULL){
        timestamped_printf("<save_system_task>: arg is NULL"); return; // this is not safe because it will tell the user it was fine
    }

    SaveSystemArgs* args = (SaveSystemArgs*) arg;

    //validate system is initialized
    if (!sys_init){
        timestamped_printf("<save_system_task>: system has not been initialized\n");
        goto other_err;
    }   

    int status = 0;
    if(CHECK_ERROR(status = xiaSaveSystem("handel_ini", (args->filepath)) != XIA_SUCCESS)){
        timestamped_printf("<save_system_task>: There was an error saving the system configuration\n");
        goto xia_err;
    }
    timestamped_printf("<save_system_task>: Saved configuration to: '%s'\n", args->filepath);
    
        return;
    xia_err:
        args->xia_status = status;
        goto cleanup;
    other_err:
        args->other_err = 1; 
    cleanup:
        return;

}



