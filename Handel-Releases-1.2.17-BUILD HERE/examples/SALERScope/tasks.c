

//#include "tasks.h"
#include <stdio.h>
#include "tasks.h"

// XIA Libraries
#include "handel.h"
#include "handel_errors.h"
#include "handel_generic.h"
#include "md_generic.h" 


#include "color_console.h"  // Custom library for changing console output colors
#include "error_messager.h" // Custom error message library
#include "timestamp_print.h"

// ---------------------------------------- Test Task ------------------------------------


void test_task(void* arg) {
    if (arg == NULL) {
        timestamped_printf("Error: arg is NULL in test_task\n");
        return;
    }

    TestTaskArgs* args = (TestTaskArgs*)arg;
    timestamped_printf("<test_task>: python user provided string: %s\n", args->user_string);

}

// Get detChan variable

typedef struct{
    int detChan;
    char* name;
    double value; // return value
    int xia_status; 
    int other_err;
} get_aquisition_value_args;

void get_aquisition_value_task(void* arg){
    
    if(arg == NULL){timestamped_printf("<get_aquisition_value_task>: arg is NULL\n"); return;}
    get_aquisition_value_args* args = (get_aquisition_value_args*) arg;
 
    int status = 0;
    status = xiaGetAcquisitionValues(args->detChan, args->name, &(args->value));
    CHECK_ERROR(status);

    args->xia_status = status;

}
