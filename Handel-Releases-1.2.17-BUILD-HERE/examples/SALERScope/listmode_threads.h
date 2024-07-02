

#ifndef LISTMODE_THREADS_H
#define LISTMODE_THREADS_H

#include <Windows.h>

typedef struct{
    int num_modules;

    char* folder_path;
} ListmodeManagerThreadParams;

typedef struct{
    int id; // corresponds to writing thread id
} ListmodeModuleThreadParams;

typedef struct{
    int id;
    char* file_path;
} ListmodeFileWriteThreadParams;


DWORD WINAPI ListmodeManagerThread(LPVOID lpParam);
DWORD WINAPI ListmodeModuleThread(LPVOID lpParam);
DWORD WINAPI ListmodeFileWriteThread(LPVOID lpParam);

void TestListmodeManagerThread();


#endif // LISTMODE_THREADS_H