#!/usr/bin/env bash
# LOG_FILE="log"   # or "myprog.log", etc.

# if [ -f "$LOG_FILE" ]; then
#     rm "$LOG_FILE"
# fi

make clean 
make
make run > output.txt
