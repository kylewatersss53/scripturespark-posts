"""Build youtube/bg/bible.mp4, the open-Bible background for the yellow-text Shorts, from the owner's clip
(youtube/bg/bible_source.mp4, 5 s, a hand on an open Bible with a yellow caption burned in). The caption is
removed by inpainting the yellow pixels (the new caption covers the same spot anyway), the clip is slowed to 6 s
and saved without sound. Needs OpenCV (pip install opencv-python-headless); run once, the result is committed.

    python3 youtube/bible_bg.py
"""
import os, subprocess, tempfile
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "bg", "bible_source.mp4")
OUT = os.path.join(HERE, "bg", "bible.mp4")

cap = cv2.VideoCapture(SRC)
tmp = tempfile.mkdtemp()
i = 0
while True:
    ok, f = cap.read()
    if not ok:
        break
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (18, 70, 90), (40, 255, 255))
    mask[:600] = 0; mask[1300:] = 0          # the caption sits in the middle band only
    mask = cv2.dilate(mask, np.ones((9, 9), np.uint8), iterations=2)
    f = cv2.inpaint(f, mask, 11, cv2.INPAINT_TELEA)
    cv2.imwrite(os.path.join(tmp, f"{i:04d}.png"), f)
    i += 1
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(tmp, "%04d.png"),
                "-vf", "setpts=1.2*PTS,fps=30,format=yuv420p", "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                OUT], check=True)
print(i, "frames ->", OUT)
