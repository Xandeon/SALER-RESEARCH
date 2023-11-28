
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
 - set up XIA Logging with:
        -xiaSetLogLevel()
        -xiaSetLogOutput()
 - added CHECK_ERROR()
 ------------------------------- 11/27/2023 -------------------------------
 - improved CHECK_ERROR() function to use getErrorMessage from error_messager.h
 - modified CHECK_ERROR() to return -1 rather than killing the program
 - added CHECK_ERROR_KILL() which still kills the program
 - added testErrorChecker() which tests the error messager for many inputs
 - added color codes so I can color command line outputs (REMOVE THIS)
*/

#include <stdio.h>
#include <stdlib.h>

#include "handel.h"
#include "handel_errors.h"

#include "error_messager.h" // Custom error message library

#include "md_generic.h" //used for logging by XIA libraries

// ANSI escape codes for text color (ONLY WORKS with Interpreters that Interpret ANSI i.e. not CMD)
#define ANSI_COLOR_RED     "\x1b[31m"
#define ANSI_COLOR_GREEN   "\x1b[32m"
#define ANSI_COLOR_YELLOW  "\x1b[33m"
#define ANSI_COLOR_BLUE    "\x1b[34m"
#define ANSI_COLOR_MAGENTA "\x1b[35m"
#define ANSI_COLOR_CYAN    "\x1b[36m"
#define ANSI_COLOR_RESET   "\x1b[0m"

static void CHECK_ERROR_KILL(int status);
static int CHECK_ERROR(int status); 
static void testErrorChecker(void);


int main(int argc, char *argv[]){

    int status;

    //read args and ini file
    char ini[256];
    
    if(argc < 2){
        printf("no .ini file provided\nUsage: .\\func_tests.exe [.ini]\n");
        exit(1);
    }

    sscanf(argv[1], "%s", ini);
    
    //set up logging, almost all functions write to a log so this is very important
    xiaSetLogLevel(MD_WARNING);
    xiaSetLogOutput("func_tests.log");

    //TestErrorChecker
    testErrorChecker();

    //load the .ini file 
    status = xiaInit(ini);
    CHECK_ERROR(status);

    return 0;
}

//----------------------------------- Error Handling Methods ----------------------------------

static void CHECK_ERROR_KILL(int status){
  
    const char* errorMessage;

    //XIA_SUCCESS = 0 in handel_errors
    //if XIA_SUCCESS is 0 proceed in compilation

    if(status != XIA_SUCCESS){
        errorMessage = getErrorMessage(status);
        printf("Error Encountered: Status = %d, %s\n", status, errorMessage);      
        exit(status); // add improved error handling rather than just killing the program
    }

    //works for standalone files but need more robust error handling for application

}

static int CHECK_ERROR(int status){
  
    const char* errorMessage;

    if(status != XIA_SUCCESS){
        errorMessage = getErrorMessage(status);
        printf(ANSI_COLOR_RED "Error Encountered: Status = %d, %s" ANSI_COLOR_RESET"\n", status, errorMessage);      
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