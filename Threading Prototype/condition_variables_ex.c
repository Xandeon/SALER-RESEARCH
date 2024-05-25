// Benjamin Waters | following tutorials

// producer consumer problem:

/*

The producer-consumer problem is a classic example that demonstrates the use of condition variables.
 In this problem, producer threads generate data and place it in a buffer, while consumer threads consume data from the buffer. 
 Condition variables are used to ensure that producers do not add data to a full buffer and consumers do not remove data from an empty buffer.

*/

#include <stdio.h>
#include <windows.h>


// Shared Resources and synch primitives
#define BUFFER_SIZE 10

int buffer[BUFFER_SIZE];
int count = 0;              // number of items in the buffer
CRITICAL_SECTION cs;
CONDITION_VARIABLE cv_not_full;         // condition variables
CONDITION_VARIABLE cv_not_empty;        // ^^


// producer thread fucntion

DWORD WINAPI Producer(LPVOID lpParam){
    int thread_id = *(int*) lpParam;

    for (int i = 0; i < 20; i++){

        EnterCriticalSection(&cs);      /// ------------ begin cs

        while(count==BUFFER_SIZE){
            // buffer is full wait for cv_not_full
            SleepConditionVariableCS(&cv_not_full, &cs, INFINITE); // <--- will wait until the  cv_not_full variable is woken up again
            // the wait can be INFINITE, or in milliseconds to add a timeout effect
        }

        // produce an item and add it to the buffer
        buffer[count] = i;
        count++;

        printf("Producer %d produced %d, count = %d\n", thread_id, i, count);

        WakeConditionVariable(&cv_not_empty); // wakes up the consumer thread which will be waiting for this in a loop like ^^^

        LeaveCriticalSection(&cs);    // -------------- end cs

        Sleep(100); // simulate work to replicate context switching
    }  

    printf("Producer Thread Done\n");

    return 0;
}


//consumer thread function

DWORD WINAPI Consumer(LPVOID lpParam){
    int thread_id = *(int*) lpParam;

    for(int i = 0; i < 20; i++){
        EnterCriticalSection(&cs);

        while(count == 0){
            // wait for cv_not_empty
            SleepConditionVariableCS(&cv_not_empty, &cs, INFINITE);
        }

        //consume

        int item = buffer[count - 1];
        count--;
        printf("Consumer %d consumed %d, count = %d\n", thread_id, item, count);

        // signal buffer is not full
        WakeConditionVariable(&cv_not_empty);
        

        LeaveCriticalSection(&cs);

        Sleep(100); // simulate work
    }

    printf("Consumer Thread Done\n");

    return 0;

}


int main(void){

    const int NUM_PRODUCERS = 2;
    const int NUM_CONSUMERS = 2;
    HANDLE producers[NUM_PRODUCERS];
    HANDLE consumers[NUM_CONSUMERS];
    int thread_ids[NUM_PRODUCERS + NUM_CONSUMERS];
    

    InitializeCriticalSection(&cs);
    InitializeConditionVariable(&cv_not_empty);
    InitializeConditionVariable(&cv_not_full);

    // Create producer threads
    for (int i = 0; i < NUM_PRODUCERS; i++) {
        thread_ids[i] = i;
        producers[i] = CreateThread(
            NULL,
            0,
            Producer,
            &thread_ids[i],
            0,
            NULL
        );

        if (producers[i] == NULL) {
            printf("Error creating producer thread %d\n", i);
            return 1;
        }
    }

     // Create consumer threads
    for (int i = 0; i < NUM_CONSUMERS; i++) {
        thread_ids[NUM_PRODUCERS + i] = i;
        consumers[i] = CreateThread(
            NULL,
            0,
            Consumer,
            &thread_ids[NUM_PRODUCERS + i],
            0,
            NULL
        );

        if (consumers[i] == NULL) {
            printf("Error creating consumer thread %d\n", i);
            return 1;
        }
    }

    // Wait for all producer threads to complete
    WaitForMultipleObjects(NUM_PRODUCERS, producers, TRUE, INFINITE);

    // Wait for all consumer threads to complete
    WaitForMultipleObjects(NUM_CONSUMERS, consumers, TRUE, INFINITE);


     // Close thread handles
    for (int i = 0; i < NUM_PRODUCERS; i++) {
        CloseHandle(producers[i]);
    }
    for (int i = 0; i < NUM_CONSUMERS; i++) {
        CloseHandle(consumers[i]);
    }

    DeleteCriticalSection(&cs);

    return 0;
}

