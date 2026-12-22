#!/bin/sh
# mix audio/bgm.wav (from bgm.py) under the narration, ducking it while the narration plays; video stream copied
# BGM: audio/bgm.wav = all of audio/gentle_history_2.mp3 (A Gentle History 2, user-supplied; also used in part 2) slowed 6.6% (atempo 0.9337, pitch kept) to fill 117.7 s, faded in/out
set -e
ffmpeg -v error -y -i kyokai4_9x16.mp4 -i audio/bgm.wav -filter_complex "[0:a]aresample=48000,asplit[n][sc];[1:a]volume='0.115+0.085*clip((t-113.6)/1.0,0,1)':eval=frame[m];[m][sc]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=700[md];[n][md]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart kyokai4_bgm_9x16.mp4
ffmpeg -v error -y -i kyokai4_reel.mp4 -i kyokai4_bgm_9x16.mp4 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -movflags +faststart kyokai4_bgm_reel.mp4
