
// SALER Research Development Source Code
// Benjamin Waters | Electroweak Interaction Group | CSM

/* File Description:
    Test File to read buffers
*/

/* Updates:
 ------------------------------- 1/12/2024 -------------------------- File Created
*/


#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <Windows.h>

char* loadIniFile(const char *filePath);

int main(int argc, char *argv[]){

    //read args and ini file
    if (argc < 2){
        printf("no .ini file provided, Usage: %s [.ini]\n", argv[0]);
        return 1;
    }
    
    char *input_config = argv[1];
    char *ini = loadIniFile(input_config);

    if (ini != NULL){
        printf("ini path : %s", ini);

        //do stuff with ini




        free(ini);
    }

    return 0;
}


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
