// Benjamin Waters | following tutorials

// mutex and semaphores are synchronization primitives

//mutex also protects resources from concurrent access, protects across different processe

// semaphores are similar, and are like a counter of how many threads are allowed to access the variables at once.

#include <stdio.h>
#include <windows.h>


int counter = 0; // <--- shared global resource
HANDLE hMutex;



DWORD WINAPI ThreadFunction(LPVOID lpParam){
    int thread_id = *(int*) lpParam;

    for(int i = 0; i < 1000; i++){

        WaitForSingleObject(hMutex, INFINITE);  // thread will wait for ownership of the object

        counter++;  // <------------- access the shared resource
        if (i % 100 == 0) {
            printf("Hello From %d, counter = %d\n", thread_id, counter);
        }

        ReleaseMutex(hMutex); // frees for other threads


        Sleep(1); // simulate work, thiswill result in mor context switching by the scheduler
    }

    printf("Thread %d done, counter = %d\n", thread_id, counter);
    return 0;
}



int main(void){
    const int NUM_THREADS = 5;
    HANDLE threads[NUM_THREADS];
    int thread_ids[NUM_THREADS];


    // setup the mutex
    hMutex = CreateMutex(NULL, FALSE, NULL);
    if (hMutex == NULL) {
        printf("CreateMutex error: %d\n", GetLastError());
        return 1;
    }

    //same (almost) example thread setup code as others
    for (int i = 0; i < NUM_THREADS; i++) {
        thread_ids[i] = i;
        threads[i] = CreateThread(
            NULL,
            0,
            ThreadFunction,
            &thread_ids[i],
            0,
            NULL
        );

        if (threads[i] == NULL) {
            printf("Error creating thread %d\n", i);
            return 1;
        }
    }

    // Wait for all threads to complete
    WaitForMultipleObjects(NUM_THREADS, threads, TRUE, INFINITE);

    // Close thread handles
    for (int i = 0; i < NUM_THREADS; i++) {
        CloseHandle(threads[i]);
    }


    // Close the mutex handle
    CloseHandle(hMutex);

    printf("All threads completed. Final counter value: %d\n", counter);

    return 0;
}