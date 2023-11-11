

#include <stdio.h>
#include <stdlib.h>

#pragma warning(disable : 4115)
#include <windows.h>

#include "handel.h"
#include "handel_errors.h"
#include "handel_constants.h"
#include "md_generic.h"


static void CHECK_ERROR(int status);

int status; 

int main (){
    printf("Hello World STJ Test 1\n");
    printf("testing xiaStartSystem()");

    status = xiaStartSystem();
    CHECK_ERROR(status);

    return 0;
}

static void CHECK_ERROR(int status)
{
    /* XIA_SUCCESS is defined in handel_errors.h */
    if (status != XIA_SUCCESS) {
        printf("Error encountered! Status = %d\n", status);
        printf("U got small pepe also\n");
        getchar();
        exit(status);
    }
}






