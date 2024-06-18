

//#include "tasks.h"
#include <stdio.h>
#include <stdlib.h>
#include <windows.h>
#include "tasks.h"
#include "handel_api_queue.h"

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

/* Unit Test
*/
void init_handel_task_UNITTEST(void){
    
    timestamped_printf("<init_handel_task_UNITTEST>: starting a test setup operation\n");
    
    InitHandelTaskArgs test_args;
    test_args.filePath = "ffs2.ini";                        // <----- This file needs to exist / be a real .ini file
    test_args.other_err = 0;
    test_args.xia_status = 0;

    HandelAPITask test_task;
    test_task.function = init_handel_task;
    test_task.argument = &test_args;

    timestamped_printf("<init_handel_task_UNITTEST>: Queuing test, this is a qualitative test.\n");
    queue_handel_api_task(&test_task, "<init_handel_task_UNITTEST>");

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

/* gets an acquisition value for a specific detchan
*/
void get_acquisition_value_task(void* arg){

    //setup args so it exists
    if(arg == NULL){
        timestamped_printf("<get_acquisition_value_task>: arg is NULL\n"); 
        goto other_err;
    }
    GetAcquisitionValueArgs* args = (GetAcquisitionValueArgs*) arg;

    //validate system state
    if (!sys_init && !sys_start){
        timestamped_printf("<get_acquisition_value_task>: system has not been initialized and started\n");
        goto other_err;
    }

    //Todo add variable validation helpers here
 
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
    if (!sys_init && !sys_start){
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


// todo LOOP OVER detectors --------------------- Test At SALER
void get_parameter_value_task(void* arg){
    if(arg==NULL){
        timestamped_printf("<get_parameter_value_task>: arg is null\n");
        goto other_err;
    }
    GetParameterValueArgs* args = (GetParameterValueArgs*) arg;

    //validate system state
    if (!sys_init && !sys_start){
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
    if (!sys_init && !sys_start){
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
    if (!sys_init && !sys_start){
        timestamped_printf("<adjust_offset_task>: system has not been initialized and started\n");
        goto other_err;
    }

    int status = 0;
    int ignored = 0;
    unsigned long run_active = 10;

    timestamped_printf("<adjust_offset_task>: Adjusting Offest to %.2f\n", args->offset);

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
