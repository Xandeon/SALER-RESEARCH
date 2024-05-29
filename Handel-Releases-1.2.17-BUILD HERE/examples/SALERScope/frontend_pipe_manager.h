
/* Benjamin Waters | CSM SALER Research | Created 5/28/2024

*/

#ifndef FRONTEND_PIPE_MANAGER_H
#define FRONTEND_PIPE_MANAGER_H

#include <windows.h>

typedef struct {
    int thread_id;
    char* name;
} ThreadInfo;


DWORD WINAPI FrontendPipeManagerThread(LPVOID lpParam);



#endif // FRONTEND_PIPE_MANAGER_H
