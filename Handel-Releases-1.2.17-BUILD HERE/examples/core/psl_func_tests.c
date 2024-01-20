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


        // PUT NEW CODE HERE ----------------------------------------------------------------

        double info[2] = {0.0, 5000.0};

        // Try To collect a trace
        printf("Attempting to Collect a Trace ... ");
        status = xiaDoSpecialRun(0, "adc_trace", &info);
        CHECK_ERROR(status);
        printf("Success ... Maybe\n");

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
        
        printf("ADC: (%lu bytes)", adcLen);
        printf("[");
        for(unsigned long i = 0; i < adcLen; i++){
            printf("%lu, ", adc[i]);
        }
        printf("]\n");

        free(adc);
        // -=--------------------------------------------------------------------------------

        free(ini);
        
        printf("Cleaning up Handel\n");
        xiaExit();
    }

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