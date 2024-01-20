
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Library for Command Line Interface
*/

#ifndef CLI_FUNCS_H
#define CLI_FUNCS_H

#define CLI_MAX_INPUT_LENGTH 1024
#define CLI_MAX_INPUT_TOKENS 32


struct Command {
    const char* name;
    void (*function)();
};


//command functions 

void helpString(void);


// internal functions

char** parse_input_string(const char* input);

char* loadIniFile(const char *filePath);
int CHECK_ERROR(int status);
int CHECK_ERROR_KILL(int status);

#endif // CLI_FUNCS_H






