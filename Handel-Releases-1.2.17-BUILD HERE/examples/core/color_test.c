
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

// entry point to test color_console.c functions

/* Updates:
------------------------------- 11/28/2023 -------------------------------
 - file created
 - tests successful for CMD
 - ANSI interpreter works in vscode
 - CMD codes also work in VSCODE to It is possible just utilize the CMD functions
*/

#include <stdio.h>

#include "color_console.h"

int main(void){
    // Example of colored text output using Windows API
    setConsoleColor(CMD_COLOR_RED);
    printf("This is red text.\n");
    
    setConsoleColor(CMD_COLOR_GREEN);
    printf("This is green text.\n");

    setConsoleColor(CMD_COLOR_YELLOW);
    printf("This is yellow text.\n");

    setConsoleColor(CMD_COLOR_BLUE);
    printf("This is blue text.\n");

    setConsoleColor(CMD_COLOR_MAGENTA);
    printf("This is magenta text.\n");

    setConsoleColor(CMD_COLOR_CYAN);
    printf("This is cyan text.\n");

    setConsoleColor(CMD_COLOR_RESET); // Reset to default color

    return 0;

}






