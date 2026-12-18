#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p 缓存 工程
clang++ -std=c++17 -O3 工程/storm_sound.cpp -o 缓存/sound
缓存/sound | ffmpeg -y -hide_banner -loglevel error -f f32le -ar 48000 -ac 2 -i - -c:a pcm_s24le 工程/147_雨与闷雷_含尾音.wav
ffmpeg -y -hide_banner -loglevel error -i 工程/147_雨与闷雷_含尾音.wav -af 'atrim=duration=5,afade=t=out:st=4.63:d=0.37:curve=hsin' -c:a pcm_s24le 工程/147_混音.wav
