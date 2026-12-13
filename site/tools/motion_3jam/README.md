# Motion graphic "3 Jam Itu Punya Siapa?" (1080×1920, 30fps, silent)

Scenes and subtitles are in `index.html` (`VO` = script lines with timing; `render(t)` draws any moment).

```
cd site/tools/motion_3jam
cp ../../assets/fonts/InterTight-Variable.woff2 .
python3 -c "s=open('index.html').read(); open('out.html','w').write(s.replace('MARK_SVG', open('../../assets/tapp-mark-white.svg').read().strip()))"
export NODE_PATH=$(npm root -g)
node shots.cjs 3 17 61        # stills for a quick check
for w in 0 1 2 3; do node render.cjs $w 4 & done; wait
printf "file 'part-%s.mp4'\n" 0 1 2 3 > list.txt && ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4
```
