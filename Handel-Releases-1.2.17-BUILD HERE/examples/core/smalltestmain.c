

#include <stdio.h>

int getChannelInformation(char* alias, int n);

int main(void){

    getChannelInformation("det", 0);

    
}

// Function that gets information on a channel from the detector alias
int getChannelInformation(char* alias, int n){

    double gain;
    char* polarity;
    char* type;
    double type_value;

    int status;

    printf("silly\n");

    //handle the channel number to get names
    char nameGain[21];
    char namePolarity[21];
    sprintf(nameGain, "channel%d__gain", n); 
    sprintf(namePolarity, "channel%d__polarity", n); 

    printf("------------ Debug info -------------\n");
    printf(nameGain);
    printf("\n");
    printf(namePolarity);

    return 0;
}