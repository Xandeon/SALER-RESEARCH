

// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Command Line Interface to build and test larger programs and functions more quickly
*/

// Standard C libraries
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// XIA Libraries
#include "handel.h"
#include "handel_errors.h"
#include "handel_generic.h"
#include "md_generic.h"     //used for logging by XIA libraries

// SALER Libraries
#include "error_messager.h" // Custom error message library
#include "color_console.h"  // Custom library for changing console output colors
#include "project_splash.h" // adds splash texts
#include "CLI_funcs.h"      // adds functions for MPX-32d that build on Handel Library


int main(){

    // Command Dictionary
    struct Command CommandDictionary[] = {
        {"help", helpString}
    };

    int numCommands = sizeof(CommandDictionary)/sizeof(CommandDictionary[0]);
    int foundCommand = 0;
    char input[CLI_MAX_INPUT_LENGTH];
    char** tokens = NULL;

    // display welcome text
    displaySplash(3);
    printf("Welcome to the BeEST / SALER Command Line Interface for the MPX-32d!\n");
    printf("Type \"help\" to get started\n");

    // main loop of program
    int run = 1;
    while(run){
        printf(">");

         // get user input
        fgets(input, sizeof(input), stdin);
        tokens = parse_input_string(input);

        if(tokens == NULL){
            fprintf(stderr, "Issue parsing input or no input found\n");
            continue;
        }
        
        //look for exit command
        if(strcmp(tokens[0], "exit") == 0){
            run = 0;
            break;
        }

        //search for entered command
        foundCommand = 0;
        for(int i = 0; i < numCommands; i++){
            if(strcmp(tokens[0], CommandDictionary[i].name) == 0 && !foundCommand){
                CommandDictionary[i].function();
                foundCommand = 1;
            }
        }

        if(foundCommand != 1){
            fprintf(stderr, "Symbol: %s not found\n", tokens[0]);
            continue;
        }

    }

    //replace with clean up function that takes pointer array to free 
    printf("Cleaning up and Exiting.\n");
    free(tokens);
    return 0;
}








