// Benjamin Waters | CSM SALER Research | 5/27/2024 

/*
    Making these files to refresh my good practices with sockets before trying to put together the complicated system.
    Also I have never done a Python to C socket before. 
*/

/*
    I  have decided to use a pipe instead

*/


#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <WinSock2.h>
#include <ws2tcpip.h>

#pragma comment(lib, "ws2_32.lib")

#define BUFFER_SIZE 1024

int main(void){
    WSADATA wasData;
    int server_fd, client_fd;
    struct sockaddr_in address;
    int opt = 1;
    int addrlen = sizeof(address);
    char buffer[BUFFER_SIZE] = {0};

    if(WSAStartup(MAKEWORD(2,2), &wasData) != 0){
        printf("WSAStartup failed: code=%d\n", WSAGetLastError);
        return 1;
    }

    //create the socket
    if ((server_fd = socket(AF_INET, SOCK_STREAM, 0)) == INVALID_SOCKET){
        printf("setsockopt failed: %d\n", WSAGetLastError());
        closesocket(server_fd);
        WSACleanup();
        return 1;
    }

    if(setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, (const char*)&opt, sizeof(opt)) != 0){
        printf("setsockopt failed: %d\n", WSAGetLastError());
        closesocket(server_fd);
        WSACleanup();
        return 1;
    }

    address.sin_family = AF_INET;
    address.sin_addr.s_addr = INADDR_ANY;
    address.sin_port = htons(8080);

    // bind the socket to the address
    if(bind(server_fd, (struct sockaddr*)&address, sizeof(address))== SOCKET_ERROR){
        printf("Bind failed: %d\n", WSAGetLastError());
        closesocket(server_fd);
        WSACleanup();
        return 1;
    }

    if (listen(server_fd, 3) == SOCKET_ERROR) {
        printf("Listen failed: %d\n", WSAGetLastError());
        closesocket(server_fd);
        WSACleanup();
        return 1;
    }

    printf("Waiting for connections...\n");


    while (1) {
        if ((client_fd = accept(server_fd, (struct sockaddr *)&address, &addrlen)) == INVALID_SOCKET) {
            printf("Accept failed: %d\n", WSAGetLastError());
            continue;
        }

        int num_read = recv(client_fd, buffer, BUFFER_SIZE, 0);
        if (num_read > 0) {
            buffer[num_read] = '\0';
            printf("Received command: %s\n", buffer);
            // Process command and prepare response
            const char *response = "RESPONSE_FROM_BACKEND";
            send(client_fd, response, strlen(response), 0);
        }

        closesocket(client_fd);
    }

    closesocket(server_fd);
    WSACleanup();
    return 0;

}

