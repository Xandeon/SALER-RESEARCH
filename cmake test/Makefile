CFLAGS = -Wno-implicit-function-declaration

all: final

final: main.o hello.o
	@echo "Compiling final"
	gcc $(CFLAGS) main.o hello.o -o final

main.o: main.c
	@echo "Compiling main"
	gcc $(CFLAGS) -c main.c

hello.o: hello.c
	@echo "Compiling hello"
	gcc $(CFLAGS) -c hello.c

clean:
	@echo "Cleaning"
	del main.o hello.o final