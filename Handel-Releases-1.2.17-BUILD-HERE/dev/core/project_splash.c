
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

// Display splash text with project logo at the beginning of console programs

/* Updates:
------------------------------- 12/04/2023 -------------------------------
 - file created
------------------------------- 12/07/2023 -------------------------------
 - fixed display issue for large BeEST spash
*/

#include <stdio.h>

#include "color_console.h"
#include "project_splash.h"

void displaySplash(int project){

    switch(project){
        case(PROJECT_SALER):
            printf("Splash code not supported yet");
            break;
        case(PROJECT_SALER_SMALL):
            printf("Splash code not supported yet");
            break;
        case(PROJECT_BEEST):
            printf("--------------------------------------------------------\n");
            printf("                      @           *                     \n");
            printf("                     (          /*                      \n");
            printf("                    *          7@         @             \n");
            setConsoleColor(CMD_COLOR_RED);
            printf("        *@* @ @ @**");
            setConsoleColor(CMD_COLOR_RESET);
            printf("&          *&        (*@        \n");
            setConsoleColor(CMD_COLOR_RED);
            printf("         @  @*@ @@<");
            setConsoleColor(CMD_COLOR_RESET);
            printf("          *          *#         \n");
            printf("               **@         **@         *@        @      \n");
            printf("              **/         &*&         ***@       )      \n");
            printf("           ****,       *******/    *****        &7      \n");
            setConsoleColor(CMD_COLOR_RED);
            printf("        @@@@@@- @@@@@@@-@@@@@@@- @@@@@@-@@@@@@@@-       \n");
            printf("        @@*--@@*@@*----*@@|----*@@|----**--@@|--*       \n");
            printf("       *@@@@@@**@@@@@*  @@@@@*  *@@@@@*    @@|*         \n");
            printf("      * @@*--@@*@@*--*  @@*--*   *---@@*  *@@|          \n");
            printf("    *   @@@@@@**@@@@@@@*@@@@@@@*@@@@@@** **@@|          \n");
            printf("        *-----* *------**------**-----* *@ *-*          \n");
            setConsoleColor(CMD_COLOR_RESET);
            printf("         ****&)       #****@@       ****@               \n");
            printf("       * @          *****          ***@                 \n");
            printf("     *@            #*@@,        /**@@                   \n");
            printf("                ****           &*@                      \n");
            printf("              **&@           &@                         \n");
            printf("           /@              @(                           \n");
            printf("--------------------------------------------------------\n");
            break;
        case(PROJECT_BEEST_SMALL):
            printf("Splash code not supported yet");
            break;
        default:
            printf("Splash code not recognized");
            break;
    }

}


