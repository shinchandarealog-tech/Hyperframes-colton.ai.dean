#!/bin/bash
# usage: voice.sh <original voiceover> ; removes "5 bigha ka" (10.985s-11.9517s = exactly 29 frames), cut on silence
ffmpeg -v error -y -i "$1" -filter_complex "[0]atrim=0:10.985,afade=t=out:st=10.967:d=0.018[a];[0]atrim=start=11.95167,asetpts=PTS-STARTPTS,afade=t=in:d=0.012[b];[a][b]concat=n=2:v=0:a=1,loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000" -b:a 192k assets/voiceover.mp3
