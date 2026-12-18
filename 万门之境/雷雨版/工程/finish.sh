#!/bin/bash
# Reproducible 24p final. Weather pass consumes raw RGB via pipes.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p 样片 检查 缓存
OUT="样片/万门之境_147号门_雷雨有声.mp4"
clang++ -std=c++17 -O3 -ffast-math 工程/rain.cpp -o 缓存/rain
ffmpeg -hide_banner -loglevel error -framerate 24 -start_number 1 -i '缓存/晴/%03d.png' -vf "format=gbrp,atadenoise=0a=.014:0b=.027:1a=.014:1b=.027:2a=.014:2b=.027:s=5:0s=1.15:1s=1.15:2s=1.15,format=rgb24" -f rawvideo - | 缓存/rain 工程/镜头轨迹.txt | ffmpeg -loglevel error -y -f rawvideo -pixel_format rgb24 -video_size 1280x630 -framerate 24 -i - -i 工程/147_混音.wav -vf 'scale=iw:ih:flags=lanczos+accurate_rnd:out_color_matrix=bt709:out_range=tv,format=yuv444p,unsharp=3:3:.215:3:3:0,format=yuv420p,setsar=1' -c:v libx264 -tune film -crf 14 -preset medium -threads 4 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -c:a aac -b:a 256k -t 5 "$OUT"
ffmpeg -loglevel error -xerror -i "$OUT" -f null -
ffprobe -loglevel error -count_frames -show_entries stream=codec_name,width,height,duration,nb_read_frames,avg_frame_rate,sample_rate,channels,color_space -of json "$OUT" > 检查/声画.json
ffmpeg -y -loglevel error -i "$OUT" -vf "select=eq(n\,0)+eq(n\,15)+eq(n\,44)+eq(n\,62)+eq(n\,86)+eq(n\,119),scale=552:272:flags=lanczos:in_color_matrix=bt709,format=rgb24,tile=2x3:padding=5:color=0x09121b" -frames:v 1 检查/六帧.png
ffmpeg -y -loglevel error -i "$OUT" -vf "select=eq(n\,0)+eq(n\,44)+eq(n\,86)+eq(n\,119),scale=390:192:flags=lanczos:in_color_matrix=bt709,format=rgb24,tile=1x4:padding=4:color=0x09121b" -frames:v 1 检查/小屏.png
cat 检查/声画.json
