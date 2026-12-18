#!/bin/bash
# Rendered frames 121-432 follow the approved 120-frame Cycles opening.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p 缓存/合片 缓存/初剪 缓存/底片 成片 母版 审片
intro=工程/147_开场锁定.mp4
master=母版/万门之境_回声_ProRes422HQ.mov
raw=缓存/合片/拼合.rgb
grade=缓存/合片/成片.rgb
mp4=成片/万门之境_回声_18秒.mp4
color=(-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709)
video=(-hide_banner -loglevel error -nostdin -y -f rawvideo -pixel_format rgb24 -video_size 1280x630 -framerate 24)
yuv='scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv'
denoise="format=gbrp,atadenoise=0a=.014:0b=.027:1a=.014:1b=.027:2a=.014:2b=.027:s=5:0s=1.15:1s=1.15:2s=1.15,format=rgb24"
function compile_rain {
 clang++ -O3 -ffast-math -std=c++17 工程/rain.cpp -o 缓存/rain
}
function cut_video {
 ffmpeg "${video[@]}" -i "$1" -i "${4:-工程/回声_18秒混音.wav}" -vf "$yuv,format=yuv420p,setsar=1" -c:v libx264 -preset medium -threads 5 -tune film -crf "$3" "${color[@]}" -c:a aac -b:a 256k -movflags +faststart -t 18 "$2"
}
function build_raw {
 compile_rain
 # Keep the approved motion and color. Its soundtrack is replaced by the original unfaded WAV.
 ffmpeg -loglevel error -nostdin -y -i "$intro" -an -vf 'scale=iw:ih:flags=lanczos+accurate_rnd:in_color_matrix=bt709,format=rgb24' -f rawvideo "$raw"
 test "$(wc -c < "$raw" | tr -d ' ')" = "290304000"
 ffmpeg -nostdin -loglevel error -framerate 24 -start_number 121 -i 缓存/底片/%04d.png -frames:v 312 -vf "$denoise" -f rawvideo - | 缓存/rain 工程/镜头轨迹.txt 121 432 | ffmpeg "${video[@]}" -i - -vf "format=gbrp,unsharp=3:3:0.184:3:3:0,format=rgb24" -f rawvideo - >> "$raw"
 test "$(wc -c < "$raw" | tr -d ' ')" = "1045094400"
}
case "$1" in
 cut)
  build_raw
  cut_video "$raw" 审片/万门之境_合片初剪.mp4 15 审片/初剪混音.wav
  ;;
 rebuild) build_raw ;;
 release)
  clang++ -std=c++17 -O3 -ffast-math 工程/conform.cpp -o 缓存/conform
  缓存/conform < "$raw" > "$grade"
  test "$(wc -c < "$grade" | tr -d ' ')" = "1045094400"
  cut_video "$grade" "$mp4" 15
  if [ "$(wc -c < "$mp4" | tr -d ' ')" -ge 48500000 ]; then
   cut_video "$grade" "$mp4" 18
  fi
  if [ "$(wc -c < "$mp4" | tr -d ' ')" -ge 48500000 ]; then
   ffmpeg "${video[@]}" -i "$grade" -i 工程/回声_18秒混音.wav -vf "$yuv,format=yuv420p,setsar=1" -c:v libx264 -threads 5 -preset medium -b:v 17700k -maxrate 18400k -bufsize 9300k "${color[@]}" -movflags +faststart -c:a aac -b:a 256k -t 18 "$mp4"
  fi
  ffmpeg "${video[@]}" -i "$grade" -i 工程/回声_18秒混音.wav -vf "$yuv,format=yuv422p10le,setsar=1" -threads 5 -c:v prores_ks -profile:v 3 -vendor apl0 "${color[@]}" -c:a pcm_s24le -t 18 "$master"
  ;;
 poster)
  clang++ -std=c++17 -O3 -ffast-math -DART 工程/rain.cpp -o 缓存/poster
  ffmpeg -nostdin -loglevel error -i 母版/无字主图_底片.png -f rawvideo -pix_fmt rgb48le - | 缓存/poster 工程/镜头轨迹.txt "$2" "$2" | ffmpeg -loglevel error -y -f rawvideo -pixel_format rgb48le -video_size 3200x1575 -i - -frames:v 1 -pix_fmt rgb48be 成片/万门之境_无字主图.png
  ;;
esac
