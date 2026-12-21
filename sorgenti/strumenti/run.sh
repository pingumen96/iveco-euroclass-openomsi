#!/bin/bash
# run.sh jobsfile : three game runs at a time, waits for all
tr '\n' '\0' < $1 | xargs -0 -P 3 -I{} bash -c './shot.sh {}'
