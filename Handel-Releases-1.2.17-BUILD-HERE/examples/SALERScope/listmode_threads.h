

#ifndef LISTMODE_THREADS_H
#define LISTMODE_THREADS_H

#include <Windows.h>
#include <stdio.h>

extern CRITICAL_SECTION shutdown_flag_lock;
extern CRITICAL_SECTION status_update_lock;

#define MAX_LISTMODE_WRITE_QUEUE_SIZE 10
#define CHECK_SHUTDOWN_FLAG if(get_shutdown_flag_setting()) break;

// ---------------------- queue structs
typedef struct {
    unsigned long* buffer;
    unsigned long bufferLen;
} ListmodeQueueItem;

typedef struct{
    ListmodeQueueItem* queue;
    int queue_size;
    CRITICAL_SECTION cs;
    CONDITION_VARIABLE queueNotEmpty;
    CONDITION_VARIABLE queueNotFull;

    int module;

} ListmodeWriteBufferQueue;

// ------------------------ param structs 
typedef struct{
    int num_modules;
    HANDLE thread_handle;

    char* folder_path;
} ListmodeManagerThreadParams;

typedef struct{
    int id; // corresponds to writing thread id
    ListmodeWriteBufferQueue* queue;     // has to correspons to the writing thread queue

} ListmodeModuleThreadParams;

typedef struct{
    int id;
    char* folder_path;
    ListmodeWriteBufferQueue* queue;

} ListmodeFileWriteThreadParams;


// status update struct
typedef struct{
    int num_modules;
    int* buffers_collected;
    double* buffers_per_second;
    int total_buffers;
    double runtime;                 //xiaGetRunData(args->detChan, "runtime", (void*)&(temp_runtime));
    int num_errors;
    int most_recent_err;

} ListmodeStatus;

extern ListmodeStatus* global_status;

ListmodeStatus* INIT__ListmodeStatusStruct(int num_modules);
void CLEANUP__ListmodeStatusStruct(ListmodeStatus* status);



void listmode_set_stop_task_args(ListmodeStopTaskArgs* args);
void init_listmode_vars();
void cleanup_listmode_vars();
void set_shutdown_flag(int setting);
int get_shutdown_flag_setting();
void kill_manager_thread(LPVOID lpParam);

DWORD WINAPI ListmodeManagerThread(LPVOID lpParam);
DWORD WINAPI ListmodeModuleThread(LPVOID lpParam);
DWORD WINAPI ListmodeFileWriteThread(LPVOID lpParam);

// module thread helpers:

void queue_and_wait(HandelAPITask* task, char* caller, void* arg);

ListmodeStartInternalArgs* INIT__ListmodeStartInternalArgs(int module_number);
ListmodeStopInternalArgs* INIT__ListmodeStopInternalArgs(int module_number);
ListmodeGetBufferStatusArgs* INIT__ListmodeGetBufferStatusArgs(int module_number);
ListmodeGetRunstateArgs* INIT__ListmodeGetRunStateArgs(int module_number);
ListmodeReadBufferArgs* INIT__ListmodeReadBufferArgs(int module_number);

// these can be generic in refactor as long as no strings // internal buffers
// might be better to keep non generic
void CLEANUP__ListmodeStartInternalArgs(ListmodeStartInternalArgs* args);
void CLEANUP__ListmodeStopInternalArgs(ListmodeStopInternalArgs* args);
void CLEANUP__ListmodeGetBufferStatusArgs(ListmodeGetBufferStatusArgs* args);
void CLEANUP__ListmodeGetRunStateArgs(ListmodeGetRunstateArgs* args);
void CLEANUP__ListmodeReadBufferArgs(ListmodeReadBufferArgs* args);

// file write thread helpers:

ListmodeWriteBufferQueue* INIT__ListmodeWriteBufferQueue(int module_number);
ListmodeQueueItem* allocate_queue_item(unsigned long* buffer, unsigned long bufferLen);
void CLEANUP_ListmodeWriteBufferQueue(ListmodeWriteBufferQueue* queue);
char* generate_filepath(char* folder_path, int module, int chunk);

void queue_write_buffer(ListmodeWriteBufferQueue* queue, unsigned long* buffer, unsigned long bufferLen);
ListmodeQueueItem* read_buffer_for_write(ListmodeWriteBufferQueue* queue);


int WriteBuffer(unsigned long *buffer, unsigned long buffer_len, FILE* f);
int ConvertBuffer(unsigned long n_bytes, unsigned long *data, unsigned short *parsed);

#endif // LISTMODE_THREADS_H
