
/* Benjamin Waters | CSM SALER Research | Created 5/28/2024

*/

#ifndef FRONTEND_PIPE_MANAGER_H
#define FRONTEND_PIPE_MANAGER_H

#include <windows.h>  
#include "commands.pb-c.h"

#define BUFFER_SIZE 4096
#define CHUNK_SIZE 4096
#define MAX_WRITE_QUEUE_SIZE 20
#define PIPE_NAME_READ "\\\\.\\pipe\\SALERInterfacePipeRead"
#define PIPE_NAME_WRITE "\\\\.\\pipe\\SALERInterfacePipeWrite"

typedef struct {
    int thread_id;
    char* name;
} ThreadInfo;

DWORD WINAPI FrontendPipeManagerThread(LPVOID lpParam);
DWORD WINAPI PipeReadThread(LPVOID lpParam);
DWORD WINAPI PipeWriteThread(LPVOID lpParam);
void queue_pipe_write(const uint8_t* response, size_t length);
void print_pipe_state(HANDLE hPipe);



extern CRITICAL_SECTION write_queue_lock;
extern CONDITION_VARIABLE writeQueueNotEmpty;


#endif // FRONTEND_PIPE_MANAGER_H
