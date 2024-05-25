// Benjamin Waters | following tutorials

#include <stdio.h>
#include <windows.h>

// obviously counting this way is less efficent than just using one thread, but this is useful for other globals

// Critical Section, good for shared resources with concurrent access

int counter = 0;        // <-- will be accessed from multiple threads, critical section does not know explicitly
CRITICAL_SECTION cs;

DWORD WINAPI ThreadFunction(LPVOID lpParam){

    int thread_id = *(int*)lpParam;

    for(int i = 0; i < 1000; i++){
        //EnterCriticalSection(&cs); // <----- ensure only one thread can access the critical section at a time
        counter++; // modify shared resource
        if(i % 100 == 0){
            printf("Hello From %d, counter = %d\n", thread_id, counter);
        }

        //LeaveCriticalSection(&cs); // <----- Frees CS for other threads
    }

    printf("Thread %d done, counter = %d\n", thread_id, counter);

    return 0;
}


int main(void){

    const int NUM_THREADS = 5;
    HANDLE threads[NUM_THREADS];
    int thread_ids[NUM_THREADS];


    InitializeCriticalSection(&cs);

    for (int i = 0; i < NUM_THREADS; i++){
        thread_ids[i] = i;
        threads[i] = CreateThread(
            NULL,               // security attributes
            0,                  // default stack size
            ThreadFunction,     // function
            &thread_ids[i],     // arguments  
            0,                  // default creation flags
            NULL);              // recieve thread identifier

        
        if (threads[i] == NULL) {
            printf("Error creating thread %d\n", i);
            DeleteCriticalSection(&cs); // delete, normally this would be included in error clean up
            return 1;
        }
    
    }

     // Wait for all threads to complete
    WaitForMultipleObjects(NUM_THREADS, threads, TRUE, INFINITE);


    for(int i=0; i < NUM_THREADS; i++){
        CloseHandle(threads[i]);
    }

    
    printf("All threads completed. Final counter value: %d\n", counter);

    // Delete the critical section
    DeleteCriticalSection(&cs);

    return 0;
}




