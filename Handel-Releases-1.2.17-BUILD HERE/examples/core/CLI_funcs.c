
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Functions for Command Line Interface
*/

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
#include "CLI_funcs.h"


/*Prints generic help string or looks up a functions usage
*/
void helpString(void){
    printf("All commands: \n");
    printf("\thelp               brings up the help menu \n");
    printf("\thelp [command]     brings up the help menu for a specific command\n");
    printf("\texit               closes the program\n");

    return;
}


/*Takes user input, provide by fgets() and returns the tokens in an array

*/
char** parse_input_string(const char* input){
    // Tokenize the input
    char delimiter[] = " ,\n";                                      // delimeters for splitting up input
    char** tokens = malloc(sizeof(char*) * CLI_MAX_INPUT_TOKENS );   // stores tokens from input
    
    if (tokens == NULL){
        fprintf(stderr, "Memory allocation failed for command. Please try again or restart the program\n");
        return NULL;
    }
    
    char* token = strtok(input, delimiter);
    int tokenCount = 0;     

    while (token != NULL && tokenCount < CLI_MAX_INPUT_TOKENS){
        tokens[tokenCount] = strdup(token);
        tokenCount++;
        token = strtok(NULL, delimiter);
    }

    tokens[tokenCount] = NULL; // Add a NULL pointer to indicate the end of tokens

    return tokens;
}


/* Loads ini file
    checks if the filepath is valid, and has read access
    "ini" must be freed outside of this function
*/ 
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


/*Basic Error Checking Function, DOES NOT STOP PROGRAM
    Checks status code and outputs error message
    status:     code returned by XIA functions. 0 = success
*/
int CHECK_ERROR(int status){
  
    const char* errorMessage;

    if(status != 0){
        errorMessage = getErrorMessage(status);
        setConsoleColor(CMD_COLOR_RED);
        printf("Error status = %d, %s\n", status, errorMessage);      
        setConsoleColor(CMD_COLOR_RESET);
    }

    return 0;

}

/*Basic Error Checking Function, This should only be used for things that can cause fatal crashes.
    Checks status code and outputs error message
    status:     code returned by XIA functions. 0 = success
*/
int CHECK_ERROR_KILL(int status){
  
    const char* errorMessage;

    if(status != 0){
        errorMessage = getErrorMessage(status);
        setConsoleColor(CMD_COLOR_RED);
        printf("FATAL: Error status = %d, %s\n", status, errorMessage);      
        setConsoleColor(CMD_COLOR_RESET);
        exit(1);
    }

    return 0;

}



