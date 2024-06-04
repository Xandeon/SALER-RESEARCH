

/* Benjamin Waters | CSM SALER Research | Created 5/28/2024

*/

#ifndef TASKS_H
#define TASKS_H

typedef struct {
    char* user_string;
} TestTaskArgs;

void test_task(void* arg);
void test_task_no_arg(void);


// initialization: ---------------------------------------

typedef struct{
    char* filePath;

    int xia_status; 
    int other_err;

} init_handel_task_args;

void init_handel_task(void* arg);
char* loadIniFile(const char *filePath);





#endif // TASKS_H
