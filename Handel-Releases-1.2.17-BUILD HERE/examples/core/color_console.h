
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

// Header for color_console.c

/* Updates:
------------------------------- 11/28/2023 -------------------------------
 - file created
*/

#ifndef COLOR_CONSOLE_H
#define COLOR_CONSOLE_H

//ANSI Color Code, work with command lines that interpret ANSI

#define ANSI_COLOR_RED     "\x1b[31m"
#define ANSI_COLOR_GREEN   "\x1b[32m"
#define ANSI_COLOR_YELLOW  "\x1b[33m"
#define ANSI_COLOR_BLUE    "\x1b[34m"
#define ANSI_COLOR_MAGENTA "\x1b[35m"
#define ANSI_COLOR_CYAN    "\x1b[36m"
#define ANSI_COLOR_RESET   "\x1b[0m"

// Color codes for text color in Windows CMD command line
#define CMD_COLOR_RED     12
#define CMD_COLOR_GREEN   10
#define CMD_COLOR_YELLOW  14
#define CMD_COLOR_BLUE    9
#define CMD_COLOR_MAGENTA 13
#define CMD_COLOR_CYAN    11
#define CMD_COLOR_RESET   7

//Function that changes consoles with "CMD_" codes
void setConsoleColor(int colorCode); 


#endif //COLOR_CONSOLE_H
