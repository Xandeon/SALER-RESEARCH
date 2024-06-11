

/* Benjamin Waters | CSM SALER Research | Created 5/28/2024

*/



#ifndef TASKS_H
#define TASKS_H

#include "md_generic.h"

typedef enum {
    TASK_TYPE_TEST,
    TASK_TYPE_INIT_HANDEL,
    TASK_TYPE_GET_AQUISITION_VALUE,
    // Add other task types as needed
} TaskType;

typedef struct {
    TaskType type;
    int task_id;
    void *args;
} TaskWrapper;


typedef struct {
    TaskType type;
    int task_id;
    // command and response
    char* user_string;
} TestTaskArgs;

void test_task(void* arg);
void test_task_no_arg(void);


// initialization: ---------------------------------------

typedef struct{
    TaskType type;
    int task_id;
    // command values
    char* filePath;
    // response values
    int xia_status; 
    int other_err;

} InitHandelTaskArgs;


#define HANDEL_LOG_PATH "SALERScope_Handel_log_"
#define HANDEL_LOG_LEVEL MD_ERROR
void init_handel_task(void* arg);                   // unregistered
char* loadIniFile(const char *filePath);            // n/a
void init_handel_task_UNITTEST(void);               // n/a


// variable access ---------------------------------------


typedef struct{
    TaskType type;
    int detChan;
    char* name;   // value name
    double value; // return value
    int xia_status; 
    int other_err;
} GetAquisitionValueArgs;
void get_aquisition_value_task(void* arg);           //unregistered


#endif // TASKS_H
