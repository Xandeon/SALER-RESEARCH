
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
 This file is used to test and learn about XIA functions, It probably won't be used
 in deployment but will be used for reference
*/

/* Updates:
 ------------------------------- 11/25/2023 -------------------------------
 - file created
 - started main() with basic handlers for arguments
 - set up Handel Logging with:
        -xiaSetLogLevel()
        -xiaSetLogOutput()
 - added CHECK_ERROR()
 ------------------------------- 11/27/2023 -------------------------------
 - improved CHECK_ERROR() function to use getErrorMessage from error_messager.h
 - modified CHECK_ERROR() to return -1 rather than killing the program
 - added CHECK_ERROR_KILL() which still kills the program
 - added testErrorChecker() which tests the error messager for many inputs
 - added ANSI color codes for command line output coloring
 ------------------------------- 11/28/2023 -------------------------------
 - Improved coloring to work in Windows CMD interpreter
 - added hardwareInfoReport() function to get hardware configuration information
        -xiaGetNumDetectors();
        -xiaGetDetectors();     get aliases
 - TODO break hardwareInfoReport() into many functions that can be used standalone (done (12/03/2023))
 - update color library to allow error print out to be a single lines rather than 3 lines
 ------------------------------- 12/03/2023 -------------------------------
 - added getChannelInformation() 
 - NOTE: xiaGetDetectorItem() can cause crashes if variables are not passed correctly for the "value"
 - added getDetectorChannelInfo() which uses getChannelInfo and xiaGetDetectorItem()
 ------------------------------- 12/04/2023 -------------------------------
 - added moduleInfoReport() which basically does the same thing as hardwareInfoReport but from another
   entry point. It enumerates the modules and channel. but it provides access to channels to 
   set up aquisition tasks
*/


// 1/12/2024 Closing this file, will be used for reference


#include <stdio.h>
#include <stdlib.h>

#include "handel.h"
#include "handel_errors.h"
#include "handel_generic.h"

#include "error_messager.h" // Custom error message library
#include "color_console.h"  // Custom library for changing console output colors
#include "project_splash.h" // adds splash texts

#include "md_generic.h" //used for logging by XIA libraries


static void CHECK_ERROR_KILL(int status);
static int CHECK_ERROR(int status); 
static void testErrorChecker(void);

static void hardwareInfoReport(void);
void getChannelInformation(char* alias, int n);
void getDetectorChannelInfo(char* alias);
void modulesInfoReport(void);


int main(int argc, char *argv[]){

    displaySplash(PROJECT_BEEST);

    printf("Starting the program: func_tests.exe\n");

    int status;

    //read args and ini file
    char ini[256];
    
    if(argc < 2){
        setConsoleColor(CMD_COLOR_YELLOW);
        printf("no .ini file provided\nUsage: .\\func_tests.exe [.ini]\n");
        setConsoleColor(CMD_COLOR_RESET);
        exit(1);
    }

    sscanf(argv[1], "%s", ini);

    //set up logging, almost all functions write to a log so this is very important
    printf("Setting the log output\n");
    status = xiaSetLogLevel(MD_WARNING);
    CHECK_ERROR(status);
    status = xiaSetLogOutput("func_tests.log");
    CHECK_ERROR(status);

    //load the .ini file 
    printf("Loading the configuration file\n");
    status = xiaInit(ini);                 //ADD BETTER ERROR HANDLING OR SUGGESTIONS FOR THIS
    CHECK_ERROR_KILL(status);

    // Start the hardware
    printf("Starting the hardware.\n");
    status = xiaStartSystem();
    CHECK_ERROR_KILL(status);
    printf("Successfully started the hardware\n");

    hardwareInfoReport();
    modulesInfoReport();


    return 0;
}

//----------------------------------- Error Handling Methods ----------------------------------

static void CHECK_ERROR_KILL(int status){
  
    const char* errorMessage;

    //XIA_SUCCESS = 0 in handel_errors
    //if XIA_SUCCESS is 0 proceed in compilation

    if(status != XIA_SUCCESS){      
        errorMessage = getErrorMessage(status);
        setConsoleColor(CMD_COLOR_RED);   
        printf("Error status = %d, %s\n", status, errorMessage); 
        setConsoleColor(CMD_COLOR_RESET);       
        exit(status); // add improved error handling rather than just killing the program
    }

    //works for standalone files but need more robust error handling for application

}

static int CHECK_ERROR(int status){
  
    const char* errorMessage;

    if(status != XIA_SUCCESS){
        errorMessage = getErrorMessage(status);
        setConsoleColor(CMD_COLOR_RED);
        printf("Error status = %d, %s\n", status, errorMessage);      
        setConsoleColor(CMD_COLOR_RESET);
        return -1;
    }

    return 0;

}

static void testErrorChecker(void){

    // function that tests the error_messager.h getErrorMessage() function

    //Check out of range values
    CHECK_ERROR(-1);
    CHECK_ERROR(999);

    for(int i = 0; i < 801; i++){
        CHECK_ERROR(i);
    }

}

// ------------------------ Hardware Information Functions ---------------------------

static void hardwareInfoReport(void){
    //these functions are also extremely useful outside the context of a simple hardware report

    unsigned int numDetectors;
    int status;

    printf("----- Hardware Information -----\n");

    status = xiaGetNumDetectors(&numDetectors); // gets the number of detectors configured in the system

    if(status != XIA_SUCCESS){
        setConsoleColor(CMD_COLOR_YELLOW);
        printf("Could not get number of detectors: \n"); // for only one MPX-32d this number will just be one
        setConsoleColor(CMD_COLOR_RESET);
        CHECK_ERROR(status);
        return;
    }

    printf("Number of detectors: %u\n", numDetectors);

    //get detector alias (this will matter more with multiple detectors (multple MPX-32d) )
    
    //allocate array of strings to hold detector aliases
    unsigned int i;
    char** detectors = NULL; 
    detectors = (char **)malloc(numDetectors * sizeof(char *));

    //check for allocation issues
    if(detectors == NULL) {
        setConsoleColor(CMD_COLOR_RED);
        printf("Error allocating memory for detector aliases array\n");
        setConsoleColor(CMD_COLOR_RED);
        return;
    }

    for(i = 0; i < numDetectors; i++){
        detectors[i] = (char *)malloc(MAXALIAS_LEN * sizeof(char));
        if(detectors[i] == NULL) {
            setConsoleColor(CMD_COLOR_RED);
            printf("Error allocating memory for detector aliases strings\n");
            setConsoleColor(CMD_COLOR_RED);
            return;
        }
    }

    status = xiaGetDetectors(detectors);
    if(status != XIA_SUCCESS){
        setConsoleColor(CMD_COLOR_RED);
        printf("Error getting detector aliases:\n");
        setConsoleColor(CMD_COLOR_RESET);
        CHECK_ERROR(status);
        return;
    } //done getting detector alias
   
    // --------------------------------------------- get channel information (for each detector)--------------
    
    for(i = 0; i < numDetectors; i++){
        getDetectorChannelInfo(detectors[0]);
    }

    // free allocated memory --------------------------------------------------------------------------
    for(i = 0; i < numDetectors; i++){
        free((void *)detectors[i]);
    }
    free(detectors); 

}

/*
(current iteration only prints output)
gets and prints the values:
    -number_of_channels
    -type
    -type_value
    -channel gain
    -channel polarity
*/
void getDetectorChannelInfo(char* alias){
    
    int status = XIA_SUCCESS;
    
    //print detector alias
    setConsoleColor(CMD_COLOR_GREEN);
    printf("Detector alias: %s\n", alias);
    setConsoleColor(CMD_COLOR_RESET);

    //get number of channels for current detector
    unsigned int numChannels;
    status = xiaGetDetectorItem(alias, "number_of_channels", &numChannels);

    if(status != XIA_SUCCESS){
        setConsoleColor(CMD_COLOR_RED);
        printf("Error getting number of channels from detector: %s\n", alias);
        setConsoleColor(CMD_COLOR_RESET);
        CHECK_ERROR_KILL(status);
    }
    
    //get type and type value for detector
    char type[15];
    double type_value;
    status = xiaGetDetectorItem(alias, "type", &type); //get type
    CHECK_ERROR(status);
    printf("\ttype: %s\n", type);

    status = xiaGetDetectorItem(alias, "type_value", &type_value); // get type_value
    CHECK_ERROR(status);
    printf("\ttype_value: %lf\n", type_value);
     
    // print out channel information for detector
    printf("\tNumber of Channels: %u\n", numChannels);
    for(unsigned int i = 0; i < numChannels; i++){
        getChannelInformation(alias, i);
    }
}

// Function that gets information on a channel from the detector alias (used in getDetectorChannelInfo)
void getChannelInformation(char* alias, int n){

    double gain;
    char polarity[4];
    
    int status = XIA_SUCCESS;

    printf("\t\t");

    //convert channel number into names
    char nameGain[21];
    char namePolarity[24];
    sprintf(nameGain, "channel%d_gain", n); 
    sprintf(namePolarity, "channel%d_polarity", n); 

    status = xiaGetDetectorItem(alias, nameGain, &gain);    //get channel gain
    CHECK_ERROR(status);

    status = xiaGetDetectorItem(alias, namePolarity, (void *)&polarity); //get channel polarity
    CHECK_ERROR(status);

    printf("channel %d: preamplifier gain = %lf, polarity = %s\n", n, gain, polarity);

}

// functions to get detChans and access aquisition parameters ------------------------

void modulesInfoReport(void){
    int status = XIA_SUCCESS;
    unsigned int numModules;

    //get number of defined modules 
    status = xiaGetNumModules(&numModules);
    if(status != XIA_SUCCESS){
        setConsoleColor(CMD_COLOR_RED);
        printf("Error getting number of modules\n");
        setConsoleColor(CMD_COLOR_RESET);
        CHECK_ERROR_KILL(status);
    }

    printf("Number of defined modules: %u\n", numModules);

    // get module aliases ------------------------------------------------------------ 
    unsigned int i;
    char** modules = NULL;

    //allocate memory for aliases
    modules = (char**)malloc(numModules*sizeof(char*));
    if(modules == NULL){
        setConsoleColor(CMD_COLOR_RED);
        printf("Error allocating memory for module aliases");
        setConsoleColor(CMD_COLOR_RESET);
        return; 
    }
    for(i = 0; i < numModules; i++){
        modules[i] = (char*)malloc(MAXALIAS_LEN*sizeof(char));
        if(modules[i] == NULL){
            setConsoleColor(CMD_COLOR_RED);
            printf("Error allocating memory for module aliases");
            setConsoleColor(CMD_COLOR_RESET);
            return; // need to fix this for application
        }
    }

    // get modules
    status = xiaGetModules(modules);
    if(status != XIA_SUCCESS){
        setConsoleColor(CMD_COLOR_RED);
        printf("Error getting module alias");
        setConsoleColor(CMD_COLOR_RESET);
        CHECK_ERROR(status);
        return; // need to fix this for application
    }

    //get module information and detChanss
    for(i = 0; i < numModules; i++){
        setConsoleColor(CMD_COLOR_GREEN);
        printf("Module alias: %s\n", modules[i]);
        setConsoleColor(CMD_COLOR_RESET);

        char module_type[MAXITEM_LEN];
        status = xiaGetModuleItem(modules[i], "module_type", &module_type);
        CHECK_ERROR(status);
        printf("\tModule type: %s\n", module_type);

        char interface[MAXITEM_LEN];
        status = xiaGetModuleItem(modules[i], "interface", &interface);
        CHECK_ERROR(status);
        printf("\tInteface: %s\n", interface);

        unsigned int numChannels;
        status = xiaGetModuleItem(modules[i], "number_of_channels", &numChannels);
        CHECK_ERROR(status);
        printf("\tNumber of channels: %u\n", numChannels);

        //get channel specific info
        for(unsigned int j = 0; j < numChannels; j++){
            
            char nameChannelAlias[25];
            char nameChannelDetector[25];
            //char nameChannelGain[25];
            sprintf(nameChannelAlias, "channel%d_alias", j); 
            sprintf(nameChannelDetector, "channel%d_detector", j); 
            //sprintf(nameChannelGain, "channel%d_gain", j); 

            int channel_alias;
            char channel_detector[MAXITEM_LEN];
            //double channel_gain;

            status = xiaGetModuleItem(modules[i], nameChannelAlias, &channel_alias);
            CHECK_ERROR(status);

            status = xiaGetModuleItem(modules[i], nameChannelDetector, &channel_detector);
            CHECK_ERROR(status);

            //gain not working in this version
            //status = xiaGetModuleItem(modules[i], nameChannelGain, &channel_gain);
            //CHECK_ERROR(status);

            printf("\t\tchannel alias: %d, associated detector: %s\n", channel_alias, channel_detector);

        }
    }
    
    //free allocated memory
    for(i = 0; i < numModules; i++){
        free((void *)modules[i]);
    }
    free(modules);
}














