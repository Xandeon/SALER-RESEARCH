
#include <stdio.h>
#include <stdlib.h>
#include <Windows.h>


int main(void){

    int counter = 0;
    while(1){
        printf("Hello: %d\n", counter++);
        fflush(stdout);
        Sleep(1000);
    }

}


