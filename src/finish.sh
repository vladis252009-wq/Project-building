#!/bin/bash
# finish.sh FRAMES_DIR MIX.wav OUT.mp4 : bloom, vignette, 1080x1920, cut to black at 25.6-26.0s
set -e
D=$(mktemp -d); for i in $(seq 0 719); do n=$(printf %05d $i); if [ -f "$1/$n.png" ]; then ln -s "$(realpath "$1/$n.png")" $D/$n.png; elif [ $i -ge 614 ] && [ $i -lt 624 ]; then ffmpeg -v error -f lavfi -i color=black:s=720x1280 -frames:v 1 -pix_fmt rgb24 $D/$n.png; else echo "missing frame $n"; exit 1; fi; done
ffmpeg -v error -y -framerate 24 -i $D/%05d.png -i "$2" -filter_complex "[0:v]format=gbrp,scale=1080:1920:flags=lanczos,format=gbrp,split[a][b];[b]scale=270:480,colorlevels=rimin=.55:gimin=.55:bimin=.55,gblur=sigma=11,scale=1080:1920:flags=bicubic,format=gbrp[g];[a][g]blend=all_mode=screen:all_opacity=.38,format=gbrp,eq=contrast=1.06:saturation=1.12:gamma=1.12:brightness=.025,unsharp=5:5:.45,vignette=PI/11,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx264 -preset slow -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart -t 30 "$3"
rm -r "$D"
