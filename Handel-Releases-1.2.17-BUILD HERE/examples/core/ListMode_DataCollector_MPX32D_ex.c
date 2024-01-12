#include <stdio.h>
#include <stdlib.h>
#include "handel.h"
#include "handel_generic.h"
#include "handel_errors.h"

// Define a structure for an event record
typedef struct {
    unsigned int tag;          // Event Tag Word
    unsigned int channel;      // Channel identifier
    unsigned int status;       // External logic input state
    unsigned int energy;       // Event energy
    unsigned long long timestamp;  // Real Time Stamp (64-bit)
} EventRecord;

// Initialize the Handel library and start the system
int initialize_system(const char *ini_file) {
    int status;

    status = xiaInit(ini_file);
    if (status != XIA_SUCCESS) {
        fprintf(stderr, "Error initializing Handel: %d\n", status);
        return status;
    }

    status = xiaStartSystem();
    if (status != XIA_SUCCESS) {
        fprintf(stderr, "Error starting Handel system: %d\n", status);
        return status;
    }

    printf("System initialized successfully\n");
    return XIA_SUCCESS;
}

// Configure system for list mode
int configure_list_mode() {
    int status;
    double mapping_mode = 3.0; // Enable list mode

    status = xiaSetAcquisitionValues(0, "MAPPINGMODE", &mapping_mode);
    if (status != XIA_SUCCESS) {
        fprintf(stderr, "Error setting list mode: %d\n", status);
        return status;
    }

    printf("List mode configured successfully\n");
    return XIA_SUCCESS;
}

// Start data acquisition run
int start_run() {
    int status = xiaStartRun(0, 0); // Start run on module 0
    if (status != XIA_SUCCESS) {
        fprintf(stderr, "Error starting data acquisition run: %d\n", status);
        return status;
    }

    printf("Data acquisition run started successfully\n");
    return XIA_SUCCESS;
}

int read_data() {
    int status;
    unsigned long buffer_length;
    unsigned short *buffer;

    printf("Reading data from the buffer...\n");

    // Get the length of the buffer first
    status = xiaGetRunData(0, "buffer_len", &buffer_length);
    if (status != XIA_SUCCESS) {
        fprintf(stderr, "Error getting buffer length: %d\n", status);
        return status;
    }

    // Allocate memory for the buffer based on the retrieved length
    buffer = (unsigned short *)malloc(buffer_length * sizeof(unsigned short));
    if (!buffer) {
        fprintf(stderr, "Unable to allocate memory for buffer\n");
        return -1;
    }

    // Retrieve the buffer data
    status = xiaGetRunData(0, "buffer_a", buffer); // Assuming you want to read buffer 'a'
    if (status != XIA_SUCCESS) {
        fprintf(stderr, "Error reading buffer data: %d\n", status);
        free(buffer);
        return status;
    }

    // Process each event record from the buffer
    // ... [Processing logic as before] ...

    free(buffer);
    printf("Data read successfully\n");
    return 0;
}

// Perform cleanup
int cleanup_system() {
    int status = xiaExit();
    if (status != XIA_SUCCESS) {
        fprintf(stderr, "Error during cleanup: %d\n", status);
        return status;
    }

    printf("System cleanup completed successfully\n");
    return XIA_SUCCESS;
}

int main() {
    if (initialize_system("your_config.ini") != XIA_SUCCESS) return 1;
    if (configure_list_mode() != XIA_SUCCESS) return 1;
    if (start_run() != XIA_SUCCESS) return 1;
    if (read_data() != XIA_SUCCESS) return 1;
    if (cleanup_system() != XIA_SUCCESS) return 1;

    return 0;
}
