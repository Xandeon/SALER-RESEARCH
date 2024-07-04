

#ifndef LISTMODE_THREADS_H
#define LISTMODE_THREADS_H

#include <Windows.h>

extern CRITICAL_SECTION shutdown_flag_lock;

typedef struct{
    int num_modules;
    HANDLE thread_handle;

    char* folder_path;
} ListmodeManagerThreadParams;

typedef struct{
    int id; // corresponds to writing thread id
} ListmodeModuleThreadParams;

typedef struct{
    int id;
    char* file_path;
} ListmodeFileWriteThreadParams;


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



void TestListmodeManagerThread();


#endif // LISTMODE_THREADS_H