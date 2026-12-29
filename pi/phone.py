import os
import random
import subprocess
import time
from gpiozero import Button

AUDIO = os.path.expanduser("~/audio")
hook = Button(17)
bag = []
last = None

def next_clip():
    global bag, last
    files = [n for n in os.listdir(AUDIO)
             if n.lower().endswith((".mp3", ".wav")) and not n.startswith(".")]
    here = set(files)
    bag = [n for n in bag if n in here]
    if not bag:
        bag = files
        random.shuffle(bag)
        if len(bag) > 1 and bag[-1] == last:
            bag[0], bag[-1] = bag[-1], bag[0]
    last = bag.pop() if bag else None
    return os.path.join(AUDIO, last) if last else None

def start(clip):
    if clip.lower().endswith(".mp3"):
        cmd = ["mpg123", "-q", "-m", "-o", "alsa", clip]
    else:
        cmd = ["aplay", "-q", clip]
    return subprocess.Popen(cmd)

def wait_for_hangup():
    down = 0
    while down < 4:
        time.sleep(0.05)
        down = 0 if hook.is_pressed else down + 1

while True:
    hook.wait_for_press()
    time.sleep(0.7)
    if not hook.is_pressed:
        continue
    clip = next_clip()
    print("Playing:", clip, flush=True)
    player = start(clip) if clip else None
    wait_for_hangup()
    if player:
        player.terminate()
        player.wait()
    print("Hung up", flush=True)
