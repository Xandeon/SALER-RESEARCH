// Benjamin Waters | following tutorials

#include <stdio.h>
#include <stdlib.h>
#include <windows.h>


DWORD WINAPI ThreadFunction(LPVOID lpParam){
    int thread_id = *(int*)lpParam;
    printf("Hello from thread %d\n", thread_id);
    return 0;
}


int main(void){

    const int NUM_THREADS = 5;
    HANDLE threads[NUM_THREADS];
    int thread_ids[NUM_THREADS];


    printf("%d\n", NUM_THREADS);

    for (int i = 0; i < NUM_THREADS; i++){
        thread_ids[i] = i;
        threads[i] = CreateThread(
            NULL,   // security attributes
            0,      // default stack size
            ThreadFunction,
            &thread_ids[i],
            0,      // default creation flags
            NULL);  // recieve thread identifier

        if (threads[i] == NULL){
            printf("Error Creating Thread %d\n", i);
            return 1;
        }
    }

    WaitForMultipleObjects(NUM_THREADS, threads, TRUE, INFINITE);

    //close thread handles
    for (int i = 0; i < NUM_THREADS; i++){
        CloseHandle(threads[i]);
    }

    printf("Done");

    return 0;
}




