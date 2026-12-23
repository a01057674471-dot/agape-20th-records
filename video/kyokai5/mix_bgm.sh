#!/bin/sh
# mix audio/bgm.wav (from bgm.py) under the narration, ducking it while the narration plays; video stream copied
# BGM: audio/bgm.wav = the first 118 s of audio/gentle_history.mp3 (A Gentle History, user-supplied; part 1 used 0-89.4 s, part 3 32.9 s-end), faded in/out -- the series ends on the music it began with
set -e
ffmpeg -v error -y -i kyokai5_9x16.mp4 -i audio/bgm.wav -filter_complex "[0:a]aresample=48000,asplit[n][sc];[1:a]volume='0.16+0.12*clip((t-113.2)/1.0,0,1)':eval=frame[m];[m][sc]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=700[md];[n][md]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart kyokai5_bgm_9x16.mp4
ffmpeg -v error -y -i kyokai5_reel.mp4 -i kyokai5_bgm_9x16.mp4 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -movflags +faststart kyokai5_bgm_reel.mp4
