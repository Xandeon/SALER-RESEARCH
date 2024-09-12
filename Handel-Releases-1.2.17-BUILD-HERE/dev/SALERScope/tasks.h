

/* Benjamin Waters | CSM SALER Research | Created 5/28/2024

*/



#ifndef TASKS_H
#define TASKS_H

#include "md_generic.h"
#include <windows.h>

typedef enum {
    TASK_TYPE_TEST,
    TASK_TYPE_INIT_HANDEL,
    TASK_TYPE_START_SYSTEM,
    TASK_TYPE_GET_ACQUISITION_VALUE,
    TASK_TYPE_SET_ACQUISITION_VALUE,
    TASK_TYPE_GET_PARAMETER_VALUE,
    TASK_TYPE_SET_PARAMETER_VALUE,
    TASK_TYPE_ADJUST_OFFSET,
    TASK_TYPE_TRACE,
    TASK_TYPE_LISTMODE_START,
    TASK_TYPE_LISTMODE_STOP,
    TASK_TYPE_LISTMODE_GET_BUFFER_STATUS,
    TASK_TYPE_LISTMODE_START_INTERNAL,
    TASK_TYPE_LISTMODE_GET_RUNSTATE,
    TASK_TYPE_LISTMODE_STOP_INTERNAL,
    TASK_TYPE_LISTMODE_READ_BUFFER,
    TASK_TYPE_ANALOG_GAIN_CALIBRATE,
    TASK_TYPE_LISTMODE_GET_STATUS,
    TASK_TYPE_DISABLE_CHANNEL,
    TASK_TYPE_BIAS_SCAN,
    TASK_TYPE_SAVE_SYSTEM,
    // Add other task types as needed
    TASK_TYPE_COUNT // This should always be the last element
} TaskType;

extern const char* TaskTypeNames[];
const char* getTaskTypeName(TaskType type);

// task routes 
typedef enum{
    TASK_ROUTE_SEND_RESPONSE,
    TASK_ROUTE_SEND_INTERNAL,
    TASK_ROUTE_ASYNC_LISTMODE_STOP,
} TaskRoute;

typedef struct {
    TaskType type;
    int task_id;
    void *args;
} TaskWrapper;


typedef struct {
    TaskType type;
    TaskRoute route;
    int task_id;
    // command and response
    char* user_string;
} TestTaskArgs;

void test_task(void* arg);

// initialization: ---------------------------------------

typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;
    // command values
    char* filePath;
    // response values
    int xia_status; 
    int other_err;

} InitHandelTaskArgs;

#define HANDEL_LOG_PATH "handel_logs/SALERScope_Handel_log_"    // handel_logs name is defined separately in 
#define HANDEL_LOG_LEVEL MD_ERROR

void init_handel_task(void* arg);                   // unregistered
char* loadIniFile(const char *filePath);            // n/a

// start system: ------------------------------------------

typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;
    //return vars
    int xia_status;
    int other_err;
}StartSystemArgs;

void start_system_task(void* arg);


// variable access ---------------------------------------


typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;
    // command vars
    int detChan;
    char* name;   
    //return vars
    double value; 
    int xia_status; 
    int other_err;
} GetAcquisitionValueArgs;

void get_acquisition_value_task(void* arg);           //unregistered


typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;
    //command vars
    int detChan;
    char* name;
    double value;
    //return vars;
    // aslo return value
    int xia_status;
    int other_err;
} SetAcquisitionValueArgs;

void set_acquisition_value_task(void* arg);


typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;
    //command vars
    int detChan;
    char* name;
    //return vars
    unsigned short value;
    int xia_status;
    int other_err;
} GetParameterValueArgs;

void get_parameter_value_task(void* arg);


typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;
    //command vars
    int detChan;
    char* name;
    //return vars
    unsigned short value;
    int xia_status;
    int other_err;
} SetParameterValueArgs;

void set_parameter_value_task(void* arg);


typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;
    //command vars
    int detChan;
    double offset;
    //return vars
    int xia_status;
    int other_err;
} AdjustOffsetArgs;

void adjust_offset_task(void* arg);

typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;
    //command vars
    int detChan;
    double scale_factor;
    //return vars
    int xia_status;
    int other_err;
} AnalogGainCalibrateArgs;

void analog_gain_calibrate_task(void* arg);



typedef struct DisableChannelArgs{
    TaskType type;
    TaskRoute route;
    int task_id;
    //command vars
    int detChan;
    //return vars
    int xia_status;
    int other_err;
} DisableChannelArgs;

void disable_channel_task(void* arg);
int display_all_channel_enable_settings();
void printBinary(unsigned long num, int num_bits);

// todo implement validate_name helper function


// ------------------------------------------ TRACES

typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;
    //command vars
    int detChan;
    int sampling_interval; // nanoseconds // has to be passed like this since it is not a detector param

    //return vars;
    int num_channels;
    int trace_length;
    double elapsed_time; 
    char* timestamp; 
    unsigned long** traces;
    int xia_status;
    int other_err;
} TraceTaskArgs;

void trace_task(void* arg);
int set_trigger_defaults(int detChan);
int trace(int detChan, const double* info);


// ------------------------------------------- BIAS SCANS ----------------------------------------


typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;
    // command values
    int detChan;
    
    //return vals
    int num_channels;
    unsigned long scan_length;
    unsigned long noise_length;
    char* timestamp; // at the start of the run, UTC
    unsigned long** scans;
    unsigned long** noise;
    int xia_status;
    int other_err;
} BiasScanTaskArgs;

void bias_scan_task(void* arg);


// ------------------------------------------- Listmode --------------------------------------------

typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;

    int mode;
    int num_modules;
    char* folder_path;

    int xia_status;
    int other_err;
} ListmodeStartTaskArgs;
  
typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;

    int run_active;
    int num_modules;
    int* buffers_collected;
    double* buffers_per_second;
    int total_buffers;
    double runtime;                 //xiaGetRunData(args->detChan, "runtime", (void*)&(temp_runtime));
    int num_errors;
    int most_recent_err;


    int other_err;
} ListmodeGetStatusArgs;
    
typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;

    int xia_status;
    int other_err;
} ListmodeStopTaskArgs;

void listmode_start_task(void* arg);
void listmode_stop_task(void* arg);
void listmode_get_status_task(void* arg);

// internal tasks for listmode:

// ALL internal Tasks need these variable, AND they need to be at the same offset
typedef struct{
    TaskType type;
    TaskRoute route;
    CRITICAL_SECTION cs;
    CONDITION_VARIABLE cv;
    int task_complete;
} DefaultInternalTask;


typedef struct{
    TaskType type;
    TaskRoute route;
    CRITICAL_SECTION cs;
    CONDITION_VARIABLE cv;
    int task_complete;      

    int detChan;            // needs to be thread id * 32
    char buf;               // current buffer
    unsigned short isFull;  // status of buffer
    unsigned long pixel;    // current pixel, not named particulaly well. remnant from old devices

    int xia_status;
    int other_err;
} ListmodeGetBufferStatusArgs;

void listmode_get_buffer_status(void* arg);


typedef struct{
    TaskType type;
    TaskRoute route;
    //Thread control vars
    CRITICAL_SECTION cs;
    CONDITION_VARIABLE cv;
    int task_complete;

    //vars
    int detChan;

    int xia_status;
    int other_err;
} ListmodeStartInternalArgs;

void listmode_start_internal(void* arg);


typedef struct{
    TaskType type;
    TaskRoute route;
    //Thread control vars
    CRITICAL_SECTION cs;
    CONDITION_VARIABLE cv;
    int task_complete;

    //vars
    int detChan;

    int xia_status;
} ListmodeStopInternalArgs;

void listmode_stop_internal(void* arg);


typedef struct{
    TaskType type;
    TaskRoute route;
    //Thread control vars
    CRITICAL_SECTION cs;
    CONDITION_VARIABLE cv;
    int task_complete;

    //vars
    int detChan;

    //return
    unsigned long runActive; // 0 if not active

    int xia_status;
} ListmodeGetRunstateArgs;

void listmode_get_runstate(void* arg);


typedef struct{
    TaskType type;
    TaskRoute route;
    //Thread control vars
    CRITICAL_SECTION cs;
    CONDITION_VARIABLE cv;
    int task_complete;

    //vars
    int detChan;
    char buf;

    //return
    unsigned long bufferLen;
    unsigned long *buffer;          // might want dedicated buffers for a and b

    int xia_status;
    int other_err;
} ListmodeReadBufferArgs;

void listmode_read_buffer(void* arg);

typedef struct{
    TaskType type;
    TaskRoute route;
    int task_id;
    //Thread control vars
    CRITICAL_SECTION cs;
    CONDITION_VARIABLE cv;
    int task_complete;

    // command values
    char* filepath;
    // response values
    int xia_status; 
    int other_err;
} SaveSystemArgs;

void save_system_task(void* arg);


// struct initializers:

GetAcquisitionValueArgs* INIT__GetAcquisitionValueArgs(void);









#endif // TASKS_H
