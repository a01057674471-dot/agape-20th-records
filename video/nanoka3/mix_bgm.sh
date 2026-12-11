#!/bin/sh
# mix audio/bgm.wav (from bgm.py) under the narration, ducking it while she speaks; video stream copied
# BGM: audio/bgm.wav = 76.2 s of audio/user_bgm.mp3 from 0 s (reused start, different from day 1-2) (Peaceful Reverence, the user-supplied track), faded in/out
set -e
ffmpeg -v error -y -i nanoka3_9x16.mp4 -i audio/bgm.wav -filter_complex "[0:a]aresample=48000,asplit[n][sc];[1:a]volume='0.16+0.12*clip((t-72.0)/1.0,0,1)':eval=frame[m];[m][sc]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=700[md];[n][md]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart nanoka3_bgm_9x16.mp4
ffmpeg -v error -y -i nanoka3_reel.mp4 -i nanoka3_bgm_9x16.mp4 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -movflags +faststart nanoka3_bgm_reel.mp4
