// Standard C libraries
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <Windows.h>

// XIA Libraries
#include "handel.h"
#include "handel_errors.h"
#include "handel_generic.h"
#include "md_generic.h"     //used for logging by XIA libraries

// SALER Libraries
#include "color_console.h"  // Custom library for changing console output colors
#include "error_messager.h" // Custom error message library

char* loadIniFile(const char *filePath);
int writeADCToFile(const char *filename, const unsigned long *array, size_t length);
static int CHECK_ERROR(int status);

int main(int argc, char *argv[]){


    //read args and ini file
    if (argc < 2){
        printf("no .ini file provided, Usage: %s [.ini]\n", argv[0]);
        return 1;
    }
    
    char *input_config = argv[1];
    char *ini = loadIniFile(input_config);

    if (ini != NULL){
        printf("ini path : %s\n", ini);

        //do stuff with ini

        int status;

        //Set up Logging
        printf("Setting the log output ... ");
        status = xiaSetLogLevel(MD_DEBUG);
        CHECK_ERROR(status);
        status = xiaSetLogOutput("psl_func_tests.log");
        CHECK_ERROR(status);
        printf("Success\n");

        //initialize the system
        printf("Initializing Handel ... ");
        status = xiaInit(ini);
        CHECK_ERROR(status);
        printf("Success\n");

        //start the hardware
        printf("Starting the Hardware ... ");
        status = xiaStartSystem();
        CHECK_ERROR(status);
        printf("Success\n");


        //somehow enable PULSERENA in the firmware
        // char alias[MAXALIAS_LEN] = "firmware1";
       
        // double min_ptime;

        // status = xiaGetFirmwareItem("keyword", 0, "PULSERENA", (void *)&min_ptime);
        // if (status != XIA_SUCCESS) {
        // /* ERROR Getting PTRR 0 minimum peaking time */
        // }
        // printf("Minimum peaking time (PTRR 0) = %lf\n", min_ptime);

        unsigned short numParams = 0;
        unsigned short i;
        char name[50];
        /* Assume that a valid system has been setup here */
        status = xiaGetNumParams(0, &numParams);
        if (status != XIA_SUCCESS) {
            printf("Error getting Num Params for chan 0");
        }

        for (i = 0; i < numParams; i++) {
        
            status = xiaGetParamName(0, i, name);
            if (status != XIA_SUCCESS) {
                printf("error getting name at index %d", i);
            }
            printf("DSP Parameter Name at index = %u: %s\n", i, name);
        }

        // attempting to enable the pulser 

        printf("Attempting to set PULSERENA to 0x1 (enable) ... ");
        status = xiaSetParameter(0, "PULSERENA", 0x1);
        CHECK_ERROR(status);
        printf("SUCCESS\n");


        // ADC TRACE EXAMPLE ----------------------------------------------------------------

        double info[2] = {0.0, 1000.0 * 150}; // {?, time in nanoseconds}

        // Try To collect a trace
        printf("Attempting to Collect a Trace ... ");
        status = xiaDoSpecialRun(0, "adc_trace", &info);
        CHECK_ERROR(status);
        printf("Success\n");

        unsigned long adcLen = 0;
        unsigned long *adc = NULL;

        printf("Attempting to read trace length ... ");
        status = xiaGetSpecialRunData(0, "adc_trace_length", &adcLen);
        CHECK_ERROR(status);
        printf("Success, trace length: %lu\n", adcLen);


        printf("Attempting to read trace ... ");
        adc = (unsigned long *) malloc(adcLen * sizeof(unsigned long));
        if(adc==NULL){printf("Failed to allocate memory for ADC trace");};
        
        status = xiaGetSpecialRunData(0, "adc_trace", (void *) adc);
        printf("Success\n");
        
        printf("Saving ADC to file adc_trace_example_out.txt ... ");
        
        int write_success = 0;
        write_success = writeADCToFile("adc_trace_example_out.txt", adc, adcLen);
        if(write_success != 0){
            printf("Failed to write adc to txt file\n");
            exit(1);
        }
        printf("Success \n");


        //disable the Pulser
        printf("Attempting to set PULSERENA to 0x0 (disable) ... ");
        status = xiaSetParameter(0, "PULSERENA", 0x0);
        CHECK_ERROR(status);
        printf("SUCCESS\n");


        free(adc);
        // -=--------------------------------------------------------------------------------

        free(ini);
        
        printf("Cleaning up Handel\n");
        xiaExit();
    }

    return 0;
}


// Function to write an array of unsigned longs to a file with each number on a new line
// THIS IMPLEMENTATION IS ONLY FOR "unsigned long" VALUE TYPE
int writeADCToFile(const char *filename, const unsigned long *array, size_t length) {
    // Open the file for writing
    FILE *file = fopen(filename, "w");
    
    // Check if the file was successfully opened
    if (file == NULL) {
        perror("Error opening file");
        return 1; // Return an error code
    }

    // Write each number on a new line
    for (size_t i = 0; i < length; i++) {
        fprintf(file, "%lu\n", array[i]);
    }

    // Close the file
    fclose(file);

    return 0; 
}


// Basic Error Checking Function
static int CHECK_ERROR(int status){
  
    const char* errorMessage;

    if(status != XIA_SUCCESS){
        errorMessage = getErrorMessage(status);
        setConsoleColor(CMD_COLOR_RED);
        printf("Error status = %d, %s\n", status, errorMessage);      
        setConsoleColor(CMD_COLOR_RESET);
        exit(1);
    }

    return 0;

}

// Basic ini loading function
char* loadIniFile(const char *filePath) {
    if (GetFileAttributes(filePath) != INVALID_FILE_ATTRIBUTES) {
        printf("%s is a valid file path and can be accessed.\n", filePath);
    } else {
        printf("%s is not a valid file path or you don't have permission to access it.\n", filePath);
        return NULL;
    }

    size_t iniPathLen = strlen(filePath);
    char *ini = (char *)malloc(iniPathLen + 1);
    if (ini == NULL) {
        printf("Memory allocation failed for configuration file path.\n");
        return NULL;
    }
    strcpy(ini, filePath);

    return ini;
}