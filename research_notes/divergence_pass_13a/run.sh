#!/bin/sh
# usage: sh run.sh <tag> <options...>   (one lite run, three hold-outs, strictly sequential)
cd D:/kaggle/climate
T=$1; shift
B="K=128 histfrom=1961 tlevel=5 gearly=2 amp=0.9 pr_clip=0 center=0.5 qdm=0.8 Kp=200"
L=research_notes/divergence_pass_13a
.venv/Scripts/python.exe -P research/lite_cv.py $B "$@" holds=ssp370,ssp126,ssp585 tag=$T > $L/log_$T.txt 2>&1
grep -E "nNSE|Error" $L/log_$T.txt | cut -c1-75
