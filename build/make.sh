#!/bin/bash
# One song at a time: fetch from Drive, mix, shrink to 540p, throw the original away. Finished songs are skipped.
mkdir -p media covers; T=$(mktemp -d); bad=0
while read -r id k turn; do
  [ -s "media/$k.mp4" ] && [ -s "covers/$k.jpg" ] && continue
  echo "::group::$k"
  curl -sSfL --retry 4 --retry-delay 10 -m 900 -o $T/src "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" </dev/null
  if ! D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $T/src </dev/null); then echo "::error::$k could not be downloaded. Is the Drive folder still shared?"; bad=1; echo "::endgroup::"; continue; fi
  ffmpeg -v error -y -i $T/src -map 0:a:0 -ac 2 -ar 48000 $T/in.wav </dev/null && (cd $T && python3 "$OLDPWD/build/soothe.py" in.wav out </dev/null)
  V=""; [ "$turn" = turn ] && V="transpose=1,"
  V="${V}scale=w='if(gt(iw,ih),-2,540)':h='if(gt(iw,ih),540,-2)':flags=lanczos,fps=30"
  C=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 $T/src </dev/null | head -1)
  [[ "$C" == arib* ]] && V="$V,zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv"
  if ffmpeg -v error -y -i $T/src -i $T/out.wav -map 0:v:0 -map 1:a:0 -vf "$V,format=yuv420p" -c:v libx264 -preset medium -crf 25 -maxrate 480k -bufsize 1440k -profile:v high -g 120 \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -map_metadata -1 -movflags +faststart $T/v.mp4 </dev/null \
    && ffmpeg -v error -y -ss $(python3 -c "print($D*.35)") -i $T/v.mp4 -frames:v 1 -vf "crop='min(iw,ih)':'min(iw,ih)':(iw-ow)/2:(ih-oh)*0.45,scale=420:420" -q:v 3 "covers/$k.jpg" </dev/null
  then mv $T/v.mp4 "media/$k.mp4"; ls -la "media/$k.mp4"; else echo "::error::$k failed"; bad=1; fi
  rm -f $T/*; echo "::endgroup::"
done < build/songs.txt
exit $bad
