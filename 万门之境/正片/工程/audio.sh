#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p 工程 缓存
clang++ -std=c++17 -O3 工程/sound.cpp -o 缓存/mix
ffmpeg -nostdin -loglevel error -i 工程/原声开场.wav -f f32le -ar 48000 -ac 2 - | 缓存/mix | ffmpeg -nostdin -y -loglevel error -f f32le -ar 48000 -ac 2 -i - -c:a pcm_s24le 工程/回声_18秒混音.wav
