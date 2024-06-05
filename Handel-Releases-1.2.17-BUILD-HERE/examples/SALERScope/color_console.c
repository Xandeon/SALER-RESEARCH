
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

// colors the output of the console. Yep that is literally all this does

/* Updates:
------------------------------- 11/28/2023 -------------------------------
 - file created
 - added setConsoleColor() to change the color of the console
*/

#include <windows.h>
#include <stdio.h>

#include "color_console.h"

// Function to set text color using Windows API
void setConsoleColor(int colorCode) {
    HANDLE hConsole = GetStdHandle(STD_OUTPUT_HANDLE);
    SetConsoleTextAttribute(hConsole, colorCode);
}

