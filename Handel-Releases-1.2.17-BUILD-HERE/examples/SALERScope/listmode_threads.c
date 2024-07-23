
// Benjamin Waters | CSM SALER Research | 7/1/2024


#include "handel_api_queue.h"
#include "tasks.h"
#include "timestamp_print.h"
#include "color_console.h"
#include "listmode_threads.h"
#include "response_encoder.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

// xia libs
#include "handel.h"
#include "handel_errors.h"
#include "handel_generic.h"


// ------------------------------ Critical Sections and Other Management Variables ---------------

//tells the threads what information to populate the status update section with
// 1 = minimal, for fast listmode runs
int status_update_mode = 1; 

int num_buffers_saved = 0;

volatile int shutdownThreadFlag = 0;
CRITICAL_SECTION shutdown_flag_lock;
CRITICAL_SECTION status_update_lock;
ListmodeStopTaskArgs* stop_task_args;

// ---------------------------------------- status update functions ------------------------------

ListmodeStatus* global_status; // status update struct

ListmodeStatus* INIT__ListmodeStatusStruct(int num_modules){
    ListmodeStatus* status_init = (ListmodeStatus*)malloc(sizeof(ListmodeStatus));
    if(status_init == NULL){
        timestamped_printf("<INIT__ListmodeStatusStruct>: There was an error allocatinf space for the status update struct\n");
        return NULL;
    }

    int i;
    // init buffers collected field
    status_init->buffers_collected = (int*)malloc(num_modules * sizeof(int));
    if(status_init->buffers_collected == NULL){
        timestamped_printf("<INIT__ListmodeStatusStruct>: There was an error allocating space for the buffers_collected field\n");
        return NULL;
    }
    for(i = 0; i < num_modules; i++){
        status_init->buffers_collected[i] = 0;
    }

    // init bps field
    status_init->buffers_per_second = (double*)malloc(num_modules * sizeof(double));
    if(status_init->buffers_per_second == NULL){
        timestamped_printf("<INIT__ListmodeStatusStruct>: There was an error allocating space for the buffers_per_second field\n");
        return NULL;
    }
    for(i = 0; i < num_modules; i++){
        status_init->buffers_per_second[i] = 0;
    }

    status_init->num_modules = num_modules;
    status_init->total_buffers = 0;
    status_init->runtime = 0;
    status_init->num_errors = 0;
    status_init->most_recent_err = 0;

    return status_init;
}

void CLEANUP__ListmodeStatusStruct(ListmodeStatus* status_cleanup){
    if(status_cleanup == NULL){
        return;
    }

    if(status_cleanup->buffers_collected != NULL){
        free(status_cleanup->buffers_collected);
    }
    if(status_cleanup->buffers_per_second != NULL){
        free(status_cleanup->buffers_per_second);
    }
    free(status_cleanup);

}




//allows the api_queue_handler to send args directly to this global variable
void listmode_set_stop_task_args(ListmodeStopTaskArgs* args){
    stop_task_args = args;
}

void init_listmode_vars(){
    InitializeCriticalSection(&shutdown_flag_lock);
    InitializeCriticalSection(&status_update_lock);
}

void cleanup_listmode_vars(){
    DeleteCriticalSection(&shutdown_flag_lock);
    DeleteCriticalSection(&status_update_lock);
}

void set_shutdown_flag(int setting){
    EnterCriticalSection(&shutdown_flag_lock);

    shutdownThreadFlag = setting;
    timestamped_printf("<set_shutdown_flag>: setting listmode shutdown flag to %d\n", setting);
    LeaveCriticalSection(&shutdown_flag_lock);

}

int get_shutdown_flag_setting(){
    int setting = 0;
    EnterCriticalSection(&shutdown_flag_lock);
    setting = shutdownThreadFlag;
    LeaveCriticalSection(&shutdown_flag_lock);
    return setting;
}
// -------------------------------------- List Mode Manager Thread -------------------------------

void kill_manager_thread(LPVOID lpParam){
    ListmodeManagerThreadParams* info = (ListmodeManagerThreadParams*) lpParam;
    
    CloseHandle(info->thread_handle);

    free(info->folder_path);
    free(info);

    timestamped_printf("<kill_thread_manager>: Successfully cleaned up thread manager\n");
}

DWORD WINAPI ListmodeManagerThread(LPVOID lpParam){
    ListmodeManagerThreadParams* info = (ListmodeManagerThreadParams*) lpParam;

    int status_code = 0; // 0 is no error
    ListmodeWriteBufferQueue** queues = (ListmodeWriteBufferQueue**)malloc(info->num_modules * sizeof(ListmodeWriteBufferQueue*));
    HANDLE* ModuleThreads = (HANDLE*)malloc(info->num_modules * sizeof(HANDLE));
    HANDLE* WriteThreads = (HANDLE*)malloc(info->num_modules * sizeof(HANDLE));
    if(ModuleThreads == NULL || WriteThreads == NULL || queues == NULL){
        timestamped_printf("[ListmodeManagerThread]: There was an issue allocating memory for listmode thread handles\n");
        status_code = 1; // 1 = memory allocation issue
        goto error;
    }

    //init status update struct:
    EnterCriticalSection(&status_update_lock);
    global_status = INIT__ListmodeStatusStruct(info->num_modules);
    LeaveCriticalSection(&status_update_lock);

    int i = 0;
    for(i = 0; i < info->num_modules; i++){
        timestamped_printf("[ListmodeManagerThread]: Spawning listmode threads for module %d\n", i);

        //setup file write queue for thread module / file write pair
        queues[i] = INIT__ListmodeWriteBufferQueue(i);

        // Setup info for module thread 
        ListmodeModuleThreadParams* mod_params = (ListmodeModuleThreadParams*)malloc(sizeof(ListmodeModuleThreadParams));
        if(mod_params == NULL){
            timestamped_printf("[ListmodeManagerThread]: There was an issue allocating memory for thread %d parameters\n", i);
            status_code = 1;
            goto error;
        }
        
        mod_params->id = i;
        mod_params->queue = queues[i];
        
        ListmodeFileWriteThreadParams* write_params = (ListmodeFileWriteThreadParams*)malloc(sizeof(ListmodeFileWriteThreadParams));
        if(write_params == NULL){
            timestamped_printf("[ListmodeManagerThread]: There was an issue allocating memory for thread %d parameters\n", i);
            status_code = 1;
            goto error;
        }

        write_params->id = i;
        write_params->folder_path = info->folder_path;
        if((write_params->folder_path = _strdup(info->folder_path)) == NULL){
            timestamped_printf("[ListmodeManagerThread]: Error sending folder path to write threads\n");
            status_code = 3;
            goto error;
        }
        write_params->queue = queues[i];

        //spawn threads
        ModuleThreads[i] = CreateThread(NULL, 0, ListmodeModuleThread, mod_params, 0, NULL);
        WriteThreads[i] = CreateThread(NULL, 0, ListmodeFileWriteThread, write_params, 0, NULL);
        if(ModuleThreads[i] == NULL || WriteThreads[i] == NULL){
            timestamped_printf("[ListmodeManagerThread]: There was an issue spawning threads for module %d\n", i);
            status_code = 2; // 2 = creation error
            goto error;
        }

    }

    //wait for threads to close (by stop command) // waits for all to stop as to not stop an important operation such as a write
    WaitForMultipleObjects(info->num_modules, ModuleThreads, TRUE, INFINITE);
    WaitForMultipleObjects(info->num_modules, WriteThreads, TRUE, INFINITE);

    //send async response that listmode is actually stopped
    send_listmode_stop_task_response(stop_task_args);

    goto cleanup;
error:
    //todo this needs to be handled more gracefully, it needs to notify frontend somehow
    set_shutdown_flag(TRUE);
cleanup:
    timestamped_printf("[ListmodeManagerThread]: Starting cleanup\n");

    //init status update struct:
    EnterCriticalSection(&status_update_lock);
    CLEANUP__ListmodeStatusStruct(global_status);
    LeaveCriticalSection(&status_update_lock);

    //cleanup thread handles
    for(int j = 0; j < i; j++){
        if(queues[j] != NULL){
            CLEANUP_ListmodeWriteBufferQueue(queues[j]);
        }
        if (ModuleThreads[j] != NULL) {
            CloseHandle(ModuleThreads[j]);
        }
        if (WriteThreads[j] != NULL) {
            CloseHandle(WriteThreads[j]);
        }
    }
    free(ModuleThreads);
    free(WriteThreads);
    free(queues);

    timestamped_printf("[ListmodeManagerThread]: Exiting with status code: %d\n", status_code);
    kill_manager_thread(lpParam); // remove from handle process table
    return status_code;
}

// -------------------------------------- Module Threads -----------------------------------------


DWORD WINAPI ListmodeModuleThread(LPVOID lpParam){
    ListmodeModuleThreadParams* info = (ListmodeModuleThreadParams*) lpParam;
    timestamped_printf("[ListmodeModuleThread_%d]: Initialized\n", info->id);

    char caller[40];
    sprintf(caller, "ListmodeModuleThread_%d", info->id);

    HandelAPITask queue_task;

    // Argument initialization
    ListmodeStartInternalArgs* listmodeStartArgs = INIT__ListmodeStartInternalArgs(info->id);
    ListmodeStopInternalArgs* listmodeStopArgs = INIT__ListmodeStopInternalArgs(info->id);
    ListmodeGetBufferStatusArgs* getBufferStatusArgs = INIT__ListmodeGetBufferStatusArgs(info->id);
    ListmodeReadBufferArgs* readBufferArgs = INIT__ListmodeReadBufferArgs(info->id);

    //Start Listmode
    timestamped_printf("[ListmodeModuleThread_%d]: Starting Listmode\n", info->id);

    queue_task.function = listmode_start_internal;
    queue_task.argument = listmodeStartArgs;
    queue_handel_api_task(&queue_task, caller);

    EnterCriticalSection(&(listmodeStartArgs->cs));
    while(!listmodeStartArgs->task_complete){
        CHECK_SHUTDOWN_FLAG
        SleepConditionVariableCS(&(listmodeStartArgs->cv), &(listmodeStartArgs->cs), INFINITE);
    }
    LeaveCriticalSection(&(listmodeStartArgs->cs));
    
    if(listmodeStartArgs->xia_status != XIA_SUCCESS){
        timestamped_printf("[ListmodeModuleThread_%d]: Failed to start listmode\n", info->id);
        set_shutdown_flag(1);
        goto cleanup;
    }

    //Start acquisition loop
    timestamped_printf("[ListmodeModuleThread_%d]: Entering Main Acquisition Loop\n", info->id);

    while(TRUE){  
        CHECK_SHUTDOWN_FLAG

        // ---------------------------------------------- Loop to asks the buffer if it is full ---------------------
        queue_task.function = listmode_get_buffer_status;
        queue_task.argument = getBufferStatusArgs;

        while(!getBufferStatusArgs->isFull){
            CHECK_SHUTDOWN_FLAG
            queue_handel_api_task(&queue_task, caller);

            EnterCriticalSection(&(getBufferStatusArgs->cs));
            while(!getBufferStatusArgs->task_complete){ 
                CHECK_SHUTDOWN_FLAG
                SleepConditionVariableCS(&(getBufferStatusArgs->cv), &(getBufferStatusArgs->cs), INFINITE);
            }
            LeaveCriticalSection(&(getBufferStatusArgs->cs));
            CHECK_SHUTDOWN_FLAG

            Sleep(10);
            timestamped_printf("[ListmodeModuleThread_%d]: Buffer %c, isFull=%d, pixel=%d\n", 
                info->id, getBufferStatusArgs->buf, getBufferStatusArgs->isFull, getBufferStatusArgs->pixel);
        }
        CHECK_SHUTDOWN_FLAG

        timestamped_printf("[ListmodeModuleThread_%d]: Buffer %c is full, Reading the buffer\n", info->id, getBufferStatusArgs->buf);

        // ---------- implement read buffer here
        queue_task.function = listmode_read_buffer;
        queue_task.argument = readBufferArgs;
        queue_handel_api_task(&queue_task, caller);
        EnterCriticalSection(&(readBufferArgs->cs));
        while(!readBufferArgs->task_complete){ 
            CHECK_SHUTDOWN_FLAG
            SleepConditionVariableCS(&(readBufferArgs->cv), &(readBufferArgs->cs), INFINITE);
        }
        LeaveCriticalSection(&(readBufferArgs->cs));
        CHECK_SHUTDOWN_FLAG

        // ---------- send buffer to write thread

        // // ----------------------------------- DEBUG ---------------------------------
        // char t_caller[100];
        // sprintf(t_caller, "ListmodeModuleThread_%d-(pre-queue)", info->id);
        // PrintBufferHex((unsigned char*)readBufferArgs->buffer, readBufferArgs->bufferLen, t_caller);
        // // ----------------------------------- DEBUG ---------------------------------
        
        // ---------- send buffer to write thread
        timestamped_printf("[ListmodeModuleThread_%d]: sending buffer %c, size: %lu, to write queue\n", 
            info->id, readBufferArgs->buf, readBufferArgs->bufferLen, info->id);
        queue_write_buffer(info->queue, readBufferArgs->buffer, readBufferArgs->bufferLen);
        CHECK_SHUTDOWN_FLAG
        
        // ---------- update status update struct

        //----------- swap buffer
        EnterCriticalSection(&(getBufferStatusArgs->cs));
        EnterCriticalSection(&(readBufferArgs->cs));

        if(getBufferStatusArgs->buf == 'a'){
            timestamped_printf("[ListmodeModuleThread_%d]: swapping to buffer b\n", info->id);
            getBufferStatusArgs->buf = 'b';
            readBufferArgs->buf = 'b';
        }else{
            timestamped_printf("[ListmodeModuleThread_%d]: swapping to buffer a\n", info->id);
            getBufferStatusArgs->buf = 'a';
            readBufferArgs->buf = 'a';
        }
        //reset args
        getBufferStatusArgs->task_complete = 0;
        getBufferStatusArgs->isFull = 0;
        readBufferArgs->task_complete = 0;
        if(readBufferArgs){
            free(readBufferArgs->buffer); // make space for next buffer
            readBufferArgs->buffer = NULL;
        }
        
        LeaveCriticalSection(&(readBufferArgs->cs));
        LeaveCriticalSection(&(getBufferStatusArgs->cs));
        CHECK_SHUTDOWN_FLAG
    
    }


    // ------------------------------------ Stop Listmode --------------
    timestamped_printf("[ListmodeModuleThread_%d]: attempting to stop the run\n", info->id);
        
    queue_task.function = listmode_stop_internal;
    queue_task.argument = listmodeStopArgs;

    priority_queue_handel_api_task(&queue_task, caller);
    EnterCriticalSection(&(listmodeStopArgs->cs));
    while(!listmodeStopArgs->task_complete){ // can't break out if shutdown flag = 1 here as this has to finish
        SleepConditionVariableCS(&(listmodeStopArgs->cv), &(listmodeStopArgs->cs), INFINITE);
    }
    LeaveCriticalSection(&(listmodeStopArgs->cs));

    // wake up queue condition variables:
    WakeAllConditionVariable(&(info->queue->queueNotEmpty));
    WakeAllConditionVariable(&(info->queue->queueNotFull));

cleanup:
    // cleanup everything here
    timestamped_printf("[ListmodeModuleThread_%d]: Cleaning up\n", info->id);
    CLEANUP__ListmodeStartInternalArgs(listmodeStartArgs);
    CLEANUP__ListmodeStopInternalArgs(listmodeStopArgs);
    CLEANUP__ListmodeGetBufferStatusArgs(getBufferStatusArgs);
    CLEANUP__ListmodeReadBufferArgs(readBufferArgs);

    timestamped_printf("[ListmodeModuleThread_%d]: Exiting\n", info->id);

    info->queue = NULL; // drop the pointer so that the next free doesnt free the queue
    free(info);
    return 0;
}

// -------------------------------- Module Thread Helper Functions -------------------------------

// queues the task and does the waiting routine
void queue_and_wait(HandelAPITask* task, char* caller, void* arg){

    queue_handel_api_task(task, caller);

    DefaultInternalTask* args = (DefaultInternalTask*) args;

    EnterCriticalSection(&(args->cs));
    while(!args->task_complete){
        if(get_shutdown_flag_setting()){break;}
        SleepConditionVariableCS(&(args->cv), &(args->cs), INFINITE);
    }
    LeaveCriticalSection(&(args->cs));

}

ListmodeStartInternalArgs* INIT__ListmodeStartInternalArgs(int module_number){
    ListmodeStartInternalArgs* args = NULL;
    args = (ListmodeStartInternalArgs*)malloc(sizeof(ListmodeStartInternalArgs));
    if(args==NULL){
        timestamped_printf("<INIT__ListmodeStartInternalArgs>: memory allocation for args failed\n");
        return NULL;
    }
    args->type = TASK_TYPE_LISTMODE_START_INTERNAL;
    args->route = TASK_ROUTE_SEND_INTERNAL;
    InitializeCriticalSection(&(args->cs));
    InitializeConditionVariable(&(args->cv));
    args->task_complete = 0;
    args->other_err = 0;
    args->xia_status = 0;

    args->detChan = module_number * 32;

    return args;
}

void CLEANUP__ListmodeStartInternalArgs(ListmodeStartInternalArgs* args){
    DeleteCriticalSection(&(args->cs));
    free(args);
}

ListmodeGetBufferStatusArgs* INIT__ListmodeGetBufferStatusArgs(int module_number){
    ListmodeGetBufferStatusArgs* args = NULL;
    args = (ListmodeGetBufferStatusArgs*)malloc(sizeof(ListmodeGetBufferStatusArgs));
    if(args==NULL){
        timestamped_printf("<INIT__ListmodeGetBufferStatusArgs>: memory allocation for args failed\n");
        return NULL;
    }
    args->type = TASK_TYPE_LISTMODE_GET_BUFFER_STATUS;
    args->route = TASK_ROUTE_SEND_INTERNAL;

    InitializeCriticalSection(&(args->cs));
    InitializeConditionVariable(&(args->cv));
    args->task_complete = 0;
    args->other_err = 0;
    args->xia_status = 0;
    args->isFull = 0;
    args->pixel = 0;

    args->detChan = module_number * 32;
    args->buf = 'a';

    return args;
}

void CLEANUP__ListmodeGetBufferStatusArgs(ListmodeGetBufferStatusArgs* args){
    DeleteCriticalSection(&(args->cs));
    free(args);
}

ListmodeGetRunstateArgs* INIT__ListmodeGetRunStateArgs(int module_number){
    ListmodeGetRunstateArgs* args = NULL;
    args = (ListmodeGetRunstateArgs*)malloc(sizeof(ListmodeGetRunstateArgs));
    if(args==NULL){
        timestamped_printf("<INIT__ListmodeStartInternalArgs>: memory allocation for args failed\n");
        return NULL;
    }
    args->type = TASK_TYPE_LISTMODE_GET_RUNSTATE;
    args->route = TASK_ROUTE_SEND_INTERNAL;
    InitializeCriticalSection(&(args->cs));
    InitializeConditionVariable(&(args->cv));
    args->task_complete = 0;
    args->xia_status = 0;

    args->detChan = module_number * 32;
    args->runActive = 10;

    return args;
}

void CLEANUP__ListmodeGetRunStateArgs(ListmodeGetRunstateArgs* args){
    DeleteCriticalSection(&(args->cs));
    free(args);
}

ListmodeStopInternalArgs* INIT__ListmodeStopInternalArgs(int module_number){

    ListmodeStopInternalArgs* args = NULL;
    args = (ListmodeStopInternalArgs*)malloc(sizeof(ListmodeStopInternalArgs));
    if(args==NULL){
        timestamped_printf("<INIT__ListmodeStopInternalArgs>: memory allocation for args failed\n");
        return NULL;
    }

    args->type = TASK_TYPE_LISTMODE_STOP_INTERNAL;
    args->route = TASK_ROUTE_SEND_INTERNAL;
    InitializeCriticalSection(&(args->cs));
    InitializeConditionVariable(&(args->cv));
    args->task_complete = 0;
    args->xia_status = 0;

    args->detChan = module_number * 32;

    return args;
}

void CLEANUP__ListmodeStopInternalArgs(ListmodeStopInternalArgs* args){
    DeleteCriticalSection(&(args->cs));
    free(args);
}

ListmodeReadBufferArgs* INIT__ListmodeReadBufferArgs(int module_number){
    ListmodeReadBufferArgs* args = NULL;
    args = (ListmodeReadBufferArgs*)malloc(sizeof(ListmodeReadBufferArgs));
    if(args==NULL){
        timestamped_printf("<INIT__ListmodeReadBufferArgs>: memory allocation for args failed\n");
        return NULL;
    }

    args->type = TASK_TYPE_LISTMODE_READ_BUFFER;
    args->route = TASK_ROUTE_SEND_INTERNAL;
    InitializeCriticalSection(&(args->cs));
    InitializeConditionVariable(&(args->cv));
    args->task_complete = 0;
    args->xia_status = 0;
    args->other_err = 0;

    args->detChan = module_number * 32;
    args->buf = 'a';
    args->bufferLen = 0;
    args->buffer = NULL;

    return args;
}

void CLEANUP__ListmodeReadBufferArgs(ListmodeReadBufferArgs* args){
    DeleteCriticalSection(&(args->cs));
    free(args->buffer);
    free(args);
    // maybe free buffer here? for now definitely
}

// -------------------------------------- File Writing Threads -----------------------------------

DWORD WINAPI ListmodeFileWriteThread(LPVOID lpParam){
    ListmodeFileWriteThreadParams* info = (ListmodeFileWriteThreadParams*) lpParam;
    timestamped_printf("[ListmodeFileWriteThread_%d]: Initialized\n", info->id);
    
    ListmodeQueueItem* write_item = NULL;
    char* filepath = NULL;

    unsigned long file_size = 0;
    int num_chunks = 0;
    FILE* file = NULL;
    BOOL new_file = TRUE;

    while(TRUE){
        CHECK_SHUTDOWN_FLAG

        // generate the filepath for chunking:
        //setup file saving
        if(new_file){
            filepath = generate_filepath(info->folder_path, info->id, num_chunks);
            if(filepath != NULL){
                timestamped_printf("[ListmodeFileWriteThread_%d]: Filepath generated: %s\n,", info->id, filepath);
            }else{
                timestamped_printf("[ListmodeFileWriteThread_%d]: Filepath came back null\n,", info->id);
                goto error;
            }

            file = fopen(filepath, "wb");
            if(file == NULL){
                timestamped_printf("[ListmodeFileWriteThread_%d]: Failed to open the file for writing\n");
                goto error;
            }   
            new_file = FALSE;
            num_chunks++;
        }


        write_item = read_buffer_for_write(info->queue);
        CHECK_SHUTDOWN_FLAG
        if (write_item == NULL) {
            // todo, this never seems to happen but there should be a counter the closes after 5 tries
            timestamped_printf("[ListmodeFileWriteThread_%d]: read_buffer_for_write returned NULL\n", info->id);
            continue;
        }

        if (write_item->buffer == NULL) {
            timestamped_printf("[ListmodeFileWriteThread_%d]: Error - buffer is NULL\n", info->id);
            free(write_item);
            write_item = NULL;
            continue;
        }


        // // ----------------------------------- DEBUG ---------------------------------
        // char t_caller[100];
        // sprintf(t_caller, "ListmodeFileWriteThread_%d-(post-queue)", info->queue->module);
        // PrintBufferHex((unsigned char*)write_item->buffer, write_item->bufferLen, t_caller);
        // // ----------------------------------- DEBUG ---------------------------------

        //write the buffer to the output file
        CHECK_SHUTDOWN_FLAG
        WriteBuffer(write_item->buffer, write_item->bufferLen, file);
        CHECK_SHUTDOWN_FLAG

        // update the status struct
        CHECK_SHUTDOWN_FLAG
        EnterCriticalSection(&status_update_lock);
        num_buffers_saved++;
        timestamped_printf("[ListmodeFileWriteThread_%d]: Successfully saved, total number of buffers saved: %d\n", info->id, num_buffers_saved);
        LeaveCriticalSection(&status_update_lock);
        CHECK_SHUTDOWN_FLAG

        if (write_item->buffer != NULL) {
            free(write_item->buffer);
            write_item->buffer = NULL; // Avoid dangling pointer
        }

        //check the filesize and close the file if greater than 2 gigs
        file_size += write_item->bufferLen; // divide by 4 to convert to size of unsigned short
        if(file_size > 1024 * 1024 * 1024){
            new_file = TRUE;
            file_size = 0;
            fclose(file);
        }
        
        if(write_item != NULL){
            free(write_item);
        }


    }

    timestamped_printf("[ListmodeFileWriteThread_%d]: Cleaning up\n", info->id);

    goto cleanup;
error:
    set_shutdown_flag(1);
    // need notifier function for frontend
cleanup:

    //close file handle
    timestamped_printf("[ListmodeFileWriteThread_%d]: closing file handle\n", info->id);
    fclose(file);
    timestamped_printf("[ListmodeFileWriteThread_%d]: freeing file path\n", info->id);
    free(filepath);
    timestamped_printf("[ListmodeFileWriteThread_%d]: freeing folder path\n", info->id);
    free(info->folder_path);

    timestamped_printf("[ListmodeFileWriteThread_%d]: cleaning up queue\n", info->id);
    //cleanup remaining queue items
    if(write_item != NULL){
        if (write_item->buffer != NULL) {
            free(write_item->buffer);
            write_item->buffer = NULL; // Avoid dangling pointer
        } 
    }
    info->queue = NULL;

    timestamped_printf("[ListmodeFileWriteThread_%d]: Exiting\n", info->id);
    Sleep(10); 
    free(info);
    return 0;
}

// --------------------------------- File Writing Helper Functions -------------------------------

ListmodeWriteBufferQueue* INIT__ListmodeWriteBufferQueue(int module_number) {
    ListmodeWriteBufferQueue* queue = (ListmodeWriteBufferQueue*)malloc(sizeof(ListmodeWriteBufferQueue));
    InitializeCriticalSection(&(queue->cs));
    InitializeConditionVariable(&(queue->queueNotEmpty));
    InitializeConditionVariable(&(queue->queueNotFull));
    queue->queue = (ListmodeQueueItem*)malloc(MAX_LISTMODE_WRITE_QUEUE_SIZE*sizeof(ListmodeQueueItem));
    queue->module = module_number;
    queue->queue_size = 0;
    return queue;
}

void CLEANUP_ListmodeWriteBufferQueue(ListmodeWriteBufferQueue* queue){

    for (int i = 0; i < queue->queue_size; i++) {
        if(queue->queue[i].buffer != NULL){
            free(queue->queue[i].buffer);
        }
    }
    free(queue->queue);
    DeleteCriticalSection(&(queue->cs));
    free(queue);

}

ListmodeQueueItem* allocate_queue_item(unsigned long* buffer, unsigned long bufferLen) {
    ListmodeQueueItem* item = (ListmodeQueueItem*)malloc(sizeof(ListmodeQueueItem));
    if (item == NULL) {
        return NULL;
    }
    item->buffer = (unsigned long*)malloc(bufferLen * sizeof(unsigned long));
    if (item->buffer == NULL) {
        free(item);
        return NULL;
    }
    memcpy(item->buffer, buffer, bufferLen * sizeof(unsigned long));
    item->bufferLen = bufferLen;
    return item;
}

// generetes listmode file path for the given module at the the UTC timestamp of the beginning of the run
char* generate_filepath(char* folder_path, int module, int chunk){

    timestamped_printf("<generate_filepath>: supplied folder_path: %s\n", folder_path);

    char* path = (char*)malloc(MAX_PATH_LEN * sizeof(char));
    if(path == NULL){
        timestamped_printf("<generate_filepath>: card %d, Failed to allocate memory for filepath\n", module);
    }

    const char* extension = ".bin";
    char* timestamp = get_timestamp();
    char filename[256];

    snprintf(filename, sizeof(filename), "listmode_11_card_%d_UTC_%s_chunk%d", module, timestamp, chunk);

    timestamped_printf("<generate_filepath>: generated filename: %s\n", filename);

    // Check if the folder path is valid
    DWORD dwAttrib = GetFileAttributes(folder_path);
    if (dwAttrib == INVALID_FILE_ATTRIBUTES || !(dwAttrib & FILE_ATTRIBUTE_DIRECTORY)) {
        timestamped_printf("<generate_filepath>: card %d, Invalid folder path: %s\n", module, folder_path);
        free(path);
        return NULL;
    }

    // Construct the full path
    snprintf(path, MAX_PATH_LEN, "%s\\%s%s", folder_path, filename, extension);

    // Print debug information for the generated path
    timestamped_printf("<generate_filepath>: generated path: %s\n", path);
    
    return path;
}


// // ---------------------------------------------- queue handlers -------------------

void queue_write_buffer(ListmodeWriteBufferQueue* queue, unsigned long* buffer, unsigned long bufferLen) {
    EnterCriticalSection(&(queue->cs));

    while (queue->queue_size == MAX_LISTMODE_WRITE_QUEUE_SIZE) {
        if(get_shutdown_flag_setting()){
            timestamped_printf("<queue_write_buffer>: listmode has shut down, exiting\n");
            LeaveCriticalSection(&(queue->cs));
            return;
        }
        SleepConditionVariableCS(&(queue->queueNotFull), &(queue->cs), INFINITE);
    }

    ListmodeQueueItem* newItem = allocate_queue_item(buffer, bufferLen);
    if (newItem == NULL) {
        timestamped_printf("<queue_write_buffer>: there was an issue allocating memory for a buffer in the queue\n");
        LeaveCriticalSection(&(queue->cs));
        return;
    }
    
    //add the item to the queue
    queue->queue[queue->queue_size] = *newItem;
    queue->queue_size++;

    // // ----------------------------------- DEBUG ---------------------------------
    // char t_caller[100];
    // sprintf(t_caller, "queue_write_buffer_%d-(in-queue)", queue->module);
    // PrintBufferHex((unsigned char*)newItem->buffer, newItem->bufferLen, t_caller);
    // // ----------------------------------- DEBUG ---------------------------------

    WakeConditionVariable(&(queue->queueNotEmpty));
    LeaveCriticalSection(&(queue->cs));
}

ListmodeQueueItem* read_buffer_for_write(ListmodeWriteBufferQueue* queue) {
    EnterCriticalSection(&(queue->cs));

    while (queue->queue_size == 0) {
        if(get_shutdown_flag_setting()){
            timestamped_printf("<read_buffer_for_write>: listmode has shut down, exiting\n");
            LeaveCriticalSection(&(queue->cs));
            return NULL;
        }
        SleepConditionVariableCS(&(queue->queueNotEmpty), &(queue->cs), INFINITE);
    }

    ListmodeQueueItem* item = &(queue->queue[0]);

    timestamped_printf("<read_buffer_for_write>: buffer size out of queue: %lu\n", item->bufferLen);

    // Shift the remaining elements in the queue
    for (int i = 1; i < queue->queue_size; i++) {
        queue->queue[i - 1] = queue->queue[i];
    }
    queue->queue_size--;

    // // ----------------------------------- DEBUG ---------------------------------
    // char t_caller[100];
    // sprintf(t_caller, "read_buffer_for_write_%d-(post-queue)", queue->module);
    // PrintBufferHex((unsigned char*)item->buffer, item->bufferLen, t_caller);
    // // ----------------------------------- DEBUG ---------------------------------
    
    LeaveCriticalSection(&(queue->cs));
    WakeConditionVariable(&(queue->queueNotFull));
    return item;
}



/** Writes the buffer to a binary file in the same format as ProSpect (16-bit words).
 */
int WriteBuffer(unsigned long *buffer, unsigned long buffer_len, FILE *f){
    
    unsigned short* parsed;
    size_t source_bytes = (size_t)buffer_len * sizeof(unsigned long);
    size_t parsed_bytes = (size_t)buffer_len * sizeof(unsigned short);

    parsed = malloc(parsed_bytes);
    if (!parsed) {return 1;}
    
    ConvertBuffer(source_bytes, buffer, parsed);
    
    int result = 0;
    result = fwrite(parsed, parsed_bytes, 1, f);
    if(result < 0){
        printf("Error writing buffer to output file\n");
        return 1;
    }
    free(parsed);

    return 0;
}

/** Converts a list mode buffer to unsigned short as ProSpect does for writing
 * binary files. The mapping data is expected as unsigned longs, of which we
 * will pick off only the lower 16-bits.
 */
int ConvertBuffer(unsigned long n_bytes, unsigned long *data, unsigned short *parsed){
    unsigned long i;
    unsigned long j;

    unsigned short *us_data = NULL;

    us_data = (unsigned short *)data;
  
    for (i = 0, j = 0; i < (n_bytes / 2); i += 2, j++) {
        parsed[j] = us_data[i];
    }

    return 0;
}

