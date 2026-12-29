#!/bin/bash
# Step 1 of 2. Run once on a fresh Raspberry Pi OS Lite:  bash 1-base-setup.sh
# Sets up the Speaker Bonnet, the volume control and the player, then asks you to restart.
set -e
cd "$(dirname "$0")"
[ "$(id -u)" != 0 ] || { echo "Run it without sudo: bash 1-base-setup.sh"; exit 1; }
if [ "$(findmnt -n -o FSTYPE /)" = overlay ]; then
  echo "The memory card protection is on. Turn it off in raspi-config, restart, and run this again."; exit 1
fi
CONFIG=/boot/firmware/config.txt
[ -f "$CONFIG" ] || CONFIG=/boot/config.txt

sudo apt-get update
sudo apt-get install -y mpg123 alsa-utils python3-gpiozero python3-lgpio

# Sound: use only the Speaker Bonnet, so it is always card 0
[ -f "$CONFIG.before-movie-phone" ] || sudo cp "$CONFIG" "$CONFIG.before-movie-phone"
sudo sed -i -e 's/^dtparam=audio=on/#&/' -e 's/^dtoverlay=vc4-kms-v3d$/&,noaudio/' "$CONFIG"
grep -q '^dtoverlay=max98357a' "$CONFIG" || printf '\n[all]\ndtoverlay=max98357a\n' | sudo tee -a "$CONFIG" >/dev/null

# "Phone" is the volume control. dmix lets the silence below play under the quotes.
sudo tee /etc/asound.conf >/dev/null <<'EOF'
pcm.!default {
    type plug
    slave.pcm "phonevolume"
}
pcm.phonevolume {
    type softvol
    slave.pcm "phonemix"
    control { name "Phone"; card 0 }
}
pcm.phonemix {
    type dmix
    ipc_key 1024
    slave {
        pcm "hw:0,0"
        format S16_LE
        rate 44100
        channels 2
    }
}
ctl.!default {
    type hw
    card 0
}
EOF

mkdir -p "$HOME/audio"
cp phone.py "$HOME/phone.py"

sudo tee /etc/systemd/system/phone.service >/dev/null <<EOF
[Unit]
Description=Play a movie quote when the handset is lifted
After=sound.target
[Service]
User=$USER
WorkingDirectory=$HOME
ExecStart=/usr/bin/python3 $HOME/phone.py
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
EOF

# Constant silence keeps the amplifier awake, which stops it popping
sudo tee /etc/systemd/system/silence.service >/dev/null <<EOF
[Unit]
Description=Keep the phone's amplifier awake
After=sound.target
[Service]
User=$USER
ExecStart=/usr/bin/aplay -q -D default -t raw -r 44100 -c 2 -f S16_LE /dev/zero
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable -q phone silence
echo
echo "Done. Restart with:  sudo reboot"
