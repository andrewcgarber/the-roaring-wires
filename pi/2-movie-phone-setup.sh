#!/bin/bash
# Step 2 of 2. Run once on the phone, unlocked:  bash 2-movie-phone-setup.sh
set -e
[ "$(id -u)" != 0 ] || { echo "Run it without sudo: bash 2-movie-phone-setup.sh"; exit 1; }
if [ "$(findmnt -n -o FSTYPE /)" = overlay ]; then
  echo "The memory card protection is still on. Turn it off first, restart, and run this again."; exit 1
fi
command -v nmcli >/dev/null || { echo "This Pi does not use NetworkManager.."; exit 1; }
[ -f "$HOME/phone.py" ] || { echo "I can't find $HOME/phone.py. Run 1-base-setup.sh first.."; exit 1; }

echo "Choose a password for the phone's own Wi-Fi: at least 12 letters or numbers, no spaces."
while :; do
  read -r -p "Wi-Fi password: " PW
  [[ "$PW" =~ ^[A-Za-z0-9-]{12,63}$ ]] && break
  echo "Use 12 or more letters, numbers or dashes."
done

dpkg -s dnsmasq-base >/dev/null 2>&1 || { sudo apt-get update; sudo apt-get install -y dnsmasq-base; }

sudo nmcli -t connection delete MoviePhone >/dev/null 2>&1 || true
sudo nmcli connection add type wifi ifname wlan0 con-name MoviePhone autoconnect no ssid MoviePhone \
  802-11-wireless.mode ap 802-11-wireless.band bg \
  802-11-wireless-security.key-mgmt wpa-psk 802-11-wireless-security.proto rsn \
  802-11-wireless-security.pairwise ccmp 802-11-wireless-security.group ccmp \
  802-11-wireless-security.pmf 1 802-11-wireless-security.psk "$PW" \
  ipv4.method shared ipv4.addresses 10.42.0.1/24 ipv6.method disabled >/dev/null

sudo tee /usr/local/bin/movie-phone >/dev/null <<EOF
#!/bin/bash
AUDIO="$HOME/audio"
EOF
sudo tee -a /usr/local/bin/movie-phone >/dev/null <<'EOF'
locked() { [ "$(findmnt -n -o FSTYPE /)" = overlay ]; }
need_open() { if locked; then echo "The phone is locked."; exit 9; fi; }
need_root() { [ "$(id -u)" = 0 ] || { echo "Use: sudo movie-phone $1"; exit 1; }; }
later() { local s=$1; shift; systemd-run -q --on-active="$s" --timer-property=AccuracySec=1s "$@"; }
restart() { sync; later 3 systemctl reboot; echo "Restarting. This takes about 3 minutes."; }
count() { find "$AUDIO" -maxdepth 1 -type f ! -name '.*' \( -iname '*.mp3' -o -iname '*.wav' \) | wc -l; }
case "$1" in
  check)
    echo "Quotes on the phone: $(count)"
    locked && echo "Protection: locked (safe to unplug)" || echo "Protection: UNLOCKED (run lock when you finish)"
    echo "Player: $(systemctl is-active phone)"
    echo "Free space: $(df -h --output=avail "$AUDIO" | tail -1 | tr -d ' ')" ;;
  unlock)
    need_root unlock
    if ! locked; then echo "Already unlocked. Nothing to do."; exit 0; fi
    raspi-config nonint disable_overlayfs
    if grep -q overlayroot=tmpfs /boot/firmware/cmdline.txt /boot/cmdline.txt 2>/dev/null; then
      echo "The protection could not be turned off."; exit 1; fi
    restart ;;
  lock)
    need_root lock
    if locked; then echo "Already locked. Nothing to do."; exit 0; fi
    raspi-config nonint enable_overlayfs
    if ! grep -q overlayroot=tmpfs /boot/firmware/cmdline.txt /boot/cmdline.txt 2>/dev/null; then
      echo "The protection could not be turned on."; exit 1; fi
    restart ;;
  volume)
    need_root volume; need_open
    [[ "$2" =~ ^[0-9]+$ ]] && [ "$2" -le 100 ] || { echo "Give a number from 0 to 100."; exit 1; }
    amixer -q -c 0 sset Phone "$2%" && alsactl store && echo "Volume is now $2%." ;;
  receive)
    need_open
    T="$AUDIO/.incoming"; rm -rf "$T"; mkdir -p "$T"
    if tar -xf - -C "$T" && [ -n "$(ls "$T")" ]; then
      find "$T" -maxdepth 1 -type f -exec mv -f -t "$AUDIO" {} +; rm -rf "$T"; sync
      echo; echo "Quotes on the phone: $(count)"
    else rm -rf "$T"; exit 1; fi ;;
  remove)
    need_open; shift
    for n in "$@"; do
      [[ "$n" =~ ^[0-9]+$ ]] || { echo "Not a number: $n"; exit 1; }
      found=
      for f in "$AUDIO/quote_$(printf %03d "$((10#$n))")_"* "$AUDIO/quote_$(printf %04d "$((10#$n))")_"*; do
        [ -f "$f" ] && { rm -f "$f"; echo "Removed $(basename "$f")"; found=1; }
      done
      [ -n "$found" ] || echo "There is no quote number $n on the phone."
    done; sync; echo "Quotes on the phone: $(count)" ;;
  home-wifi)
    need_root home-wifi; need_open
    read -r -p "Name of the home Wi-Fi, exactly as it appears (leave blank to forget it): " N
    if [ -z "$N" ]; then
      nmcli connection delete HomeWifi >/dev/null 2>&1; sync
      echo "Forgotten. Now run lock. The phone will open its own MoviePhone Wi-Fi."; exit 0; fi
    read -r -p "Password of that Wi-Fi: " P
    [ "${#P}" -ge 8 ] && [ "${#P}" -le 63 ] || { echo "A Wi-Fi password has 8 to 63 characters. Nothing was changed."; exit 1; }
    nmcli connection delete HomeWifi >/dev/null 2>&1
    nmcli connection add type wifi ifname wlan0 con-name HomeWifi autoconnect yes ssid "$N" \
      802-11-wireless-security.key-mgmt wpa-psk 802-11-wireless-security.psk "$P" >/dev/null || exit 1
    sync; echo "Saved. Now run lock. When the phone restarts, it will join \"$N\"." ;;
  wifi)   # started at boot: open the phone's own Wi-Fi when no known network answers
    need_root wifi; sleep 60
    while :; do
      nmcli -t -f DEVICE,STATE device | grep -q '^wlan0:connect' || nmcli connection up MoviePhone
      sleep 30
    done ;;
  test-wifi)
    need_root test-wifi
    echo "The MoviePhone Wi-Fi opens in 5 seconds, and this window will stop answering."
    echo "The phone restarts by itself in 10 minutes and goes back to your home Wi-Fi."
    later 600 systemctl reboot
    later 5 nmcli connection up MoviePhone ;;
  gift)
    need_root gift; need_open
    read -r -p "This makes the phone forget your home Wi-Fi and locks it. Type yes: " A
    [ "$A" = yes ] || exit 1
    nmcli -t -f UUID,TYPE connection show | awk -F: '$2=="802-11-wireless"{print $1}' | while read -r u; do
      [ "$(nmcli -g connection.id connection show "$u")" = MoviePhone ] || echo "$u"
    done > /run/movie-forget
    raspi-config nonint enable_overlayfs
    if ! grep -q overlayroot=tmpfs /boot/firmware/cmdline.txt /boot/cmdline.txt 2>/dev/null; then
      echo "The protection could not be turned on, so nothing was changed."; exit 1; fi
    echo "Done. This window will stop answering, and the phone restarts."
    echo "In about 3 minutes, look for the MoviePhone Wi-Fi."
    later 3 /bin/bash -c \
      'while read -r u; do nmcli connection delete "$u"; done < /run/movie-forget; sync; systemctl reboot' ;;
  *) echo "movie-phone check | unlock | lock | volume N | remove N | home-wifi | test-wifi | gift" ;;
esac
EOF
sudo chmod 755 /usr/local/bin/movie-phone

sudo tee /etc/systemd/system/movie-phone-wifi.service >/dev/null <<'EOF'
[Unit]
Description=Open the phone's own Wi-Fi when no known network is around
After=NetworkManager.service
[Service]
ExecStart=/usr/local/bin/movie-phone wifi
Restart=always
RestartSec=10
[Install]
WantedBy=multi-user.target
EOF

[ -f "$HOME/phone-before.py" ] || cp "$HOME/phone.py" "$HOME/phone-before.py"
cat > "$HOME/phone.py" <<'EOF'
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
EOF
sudo systemctl daemon-reload
sudo systemctl enable -q movie-phone-wifi
sudo systemctl restart phone
sleep 3
echo; movie-phone check
echo; echo "Setup finished. Lift the handset now: a quote should play."
