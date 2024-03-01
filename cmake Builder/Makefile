CC = gcc
CFLAGS = -Wall -Icore/inc -Iinc

# dirs
CORE_SRC_DIR = core/src 
CORE_OBJ_DIR = core/obj
XIA_API_SRC_DIR = src
XIA_API_OBJ_DIR = obj

# SALER source files
CORE_SRCS = $(wildcard $(CORE_SRC_DIR)/*.c)
CORE_OBJS = $(CORE_SRCS:$(CORE_SRC_DIR)/%.c=$(CORE_OBJ_DIR)/%.o)

# XIA API source files
XIA_API_SRCS = $(wildcard $(XIA_API_SRC_DIR)/*.c)
XIA_API_OBJS = $(XIA_API_SRCS:$(XIA_API_SRC_DIR)/%.c=$(XIA_API_OBJ_DIR)/%.o)

# Executable
EXEC = mpx_32d_cli.exe

# Build rule
$(EXEC): $(CORE_OBJS) $(XIA_API_OBJS)
	$(CC) $(CFLAGS) -o $@ $^

# Core object file rule
$(CORE_OBJ_DIR)/%.o: $(CORE_SRC_DIR)/%.c | $(CORE_OBJ_DIR)
	$(CC) $(CFLAGS) -c -o $@ $<

# API object file rule
$(XIA_API_OBJ_DIR)/%.o: $(XIA_API_SRC_DIR)/%.c | $(XIA_API_OBJ_DIR)
	$(CC) $(CFLAGS) -c -o $@ $<

$(CORE_OBJ_DIR):
	mkdir -p $(CORE_OBJ_DIR)

$(XIA_API_OBJ_DIR):
	mkdir -p $(XIA_API_OBJ_DIR)

clean:
	del /Q $(EXEC)
	del /Q $(subst /,\,$(CORE_OBJS))
	del /Q $(subst /,\,$(XIA_API_OBJS))

.PHONY: clean
