#!/usr/bin/env bash
set -eu
role=$1
case "$role" in analysis|body) ;; *) exit 2;; esac
root=$(cd "$2" && pwd)
toolbin=$(cd "$3" && pwd)
export PATH="$toolbin:/ucrt64/bin:/usr/bin" LC_ALL=C
cd "$root/$role-ffmpeg"
compiler=x86_64-w64-mingw32-
command -v "${compiler}gcc" nasm make
gcc --version | head -1
nasm -v
config=(
 --enable-static --disable-shared --enable-cross-compile --arch=x86_64 --target-os=mingw32
 "--cross-prefix=$compiler" --disable-autodetect --enable-w32threads
 --disable-programs --disable-doc --disable-debug --disable-avfilter --disable-avdevice --disable-network
 --disable-postproc --disable-swresample --disable-encoders --disable-decoders --disable-hwaccels
 --disable-parsers --disable-bsfs --disable-muxers --disable-demuxers --disable-protocols
 --enable-protocol=file
 --enable-demuxer=mov,matroska,avi,h264,hevc,mjpeg,rawvideo
 --enable-decoder=h264,hevc,mjpeg,mjpegb,mpeg4,vp8,rawvideo
 --enable-parser=h264,hevc,mjpeg,mpeg4video,vp8
)
if [[ "$role" == analysis ]]; then config+=(--disable-avresample); fi
./configure "${config[@]}" --prefix=/sf-probe
make -j4 AR=ar AR_CMD=ar "NM_CMD=nm -g"
