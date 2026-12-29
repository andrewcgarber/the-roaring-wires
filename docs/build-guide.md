# Build guide

You need the parts on the [parts list](parts-list.md). Wire colors and switch positions below are for that exact phone. Check every one with a multimeter, because another batch could differ.

**Never connect the phone to a telephone line once you start.** Unplug the Pi before you touch any wiring.

## 1. Prepare the memory card

1. Install [Raspberry Pi Imager](https://www.raspberrypi.com/software/) on your computer and put the microSD card in.
2. Choose **Raspberry Pi Zero W**, then **Raspberry Pi OS (other) > Raspberry Pi OS Lite (32-bit)**, then your card.
3. In the settings, set:
   - **Hostname:** `phone`
   - **Username and password:** your choice, in small letters with no spaces. Wherever this guide says `yourusername`, type the one you chose.
   - **Wi-Fi:** your home network. It is only needed during the build.
   - **SSH:** on, with password login
4. Write the card, then put it in the Pi.

The kit asks for this username the first time it connects to the phone, and remembers it.

## 2. Open the phone

The case screws are hidden **under the rubber feet**. Peel the feet off and take out the four screws.

![Drawing of the inside of the phone, showing what to cut, keep and remove](images/inside-before.png)

1. Cut the red and green wires that run from the **handset jack** to the main board, close to the board. These go to the earpiece.
2. Free the narrow white ribbon that runs from the small green switch board under the cradle, leaving it as long as you can. This is the hook switch.
3. Remove the main board.

## 3. Find the hook switch wires

Set the multimeter to the beep (continuity) setting and touch pairs of pins on the small green switch board. Two rows of three pins sit there. Call the row nearest the two pads A1 to A3, and the other row B1 to B3.

| Pins | Cradle up (handset lifted) | Cradle down (hung up) |
| --- | --- | --- |
| **B1 and B2** | **Beeps** | **Silent** |
| A2 and A3 | Silent | Beeps |

Use the ribbon wires from **B1 and B2**. Test at the loose end of the ribbon too: it should beep with the cradle up and stay silent with it down.

## 4. Connect the wires

1. Plug the Speaker Bonnet onto the Pi's pins.
2. **Earpiece:** in the green terminal marked **RIGHT**, put the red wire in **+** and the green wire in **-**. Never connect either one to ground.
3. **Hook switch:** solder one ribbon wire to the hole marked **17** and the other to **GND**. Either way round is fine.

![Solder one wire to 17 and one to GND, clear of the 5V row](images/hook-switch-solder-points.jpg)

Work in a well-aired room and wash your hands afterward, since 60/40 solder contains lead.

**Test before you power it on,** using the beep setting:

- **5V to GND:** silent. If it beeps, solder is bridging them. Fix that first.
- **17 to GND:** beeps with the cradle up, silent with it down.

## 5. Set up the software

Power on the Pi and wait a few minutes. On your computer, download this repository, open Terminal or PowerShell in its folder, and copy the scripts over:

```
scp -r pi yourusername@phone.local:
ssh yourusername@phone.local
```

On the Pi:

```
bash pi/1-base-setup.sh
sudo reboot
```

Wait 2 minutes, log in again, and check that the amplifier is found:

```
aplay -l
```

You should see one card with **MAX98357A** in its name. Then set the volume, starting low, and save it:

```
amixer sset Phone 50%
sudo alsactl store
```

If it says it can't find **Phone**, run `sudo systemctl restart silence`, wait a few seconds, and try again.

Now run the second script. It asks you to choose a password for the phone's own Wi-Fi. Write that down.

```
bash pi/2-movie-phone-setup.sh
```

## 6. Add quotes

Follow [the owner's guide](owners-guide.md) from "Set up your computer" to find, record and send your first quotes. During the build the phone is still unlocked and on your home Wi-Fi, so you can skip the steps about joining MoviePhone, unlocking and locking.

To record the 299 quotes that are already in this repository, run this in the `MoviePhone` folder on a Mac first, then use `record` and `send`:

```
grep -v 'removed$' all-quotes.txt | sed -E 's/^[0-9]+ [|] //' > new-quotes.txt
mv all-quotes.txt old-quotes.txt
```

Lift the handset. A quote should play.

## 7. Fit everything in the case

1. Turn the Pi off with `sudo poweroff`, then unplug it.
2. Tape over every loose wire end, separately.
3. Cover the metal weight in the base with electrical tape, so it can't touch the Pi.
4. Run the power cable in through an opening at the back before you stick anything down.
5. Fix the Pi in place with foam tape on its underside. If the small post is in the way, snip it off.
6. Tape the cable to the base just inside the opening, so a tug can't reach the Pi.
7. Tape over the socket marked **LINE**.

![Drawing of the base, showing where the Pi and cable go](images/pi-mounting-spot.png)

Hold the case shut and lift the handset a few times before you put the screws and feet back.

## 8. Test its own Wi-Fi, then lock it

On the Pi:

```
sudo movie-phone test-wifi
```

Within 10 minutes, join the **MoviePhone** Wi-Fi on your computer. From the `MoviePhone` folder, run:

```
uv run movie_phone.py check
```

**Only if that works,** wait for the phone to restart, log in over your home Wi-Fi again, and run:

```
sudo movie-phone gift
```

This makes the phone forget your home Wi-Fi, locks the memory card and restarts. From then on, you reach it through MoviePhone.

If you're giving it away, include a card with the Wi-Fi password and the phone's username and password.

## If something goes wrong

| Problem | Try this |
| --- | --- |
| No sound at all | Run `aplay -l`. If MAX98357A isn't listed, press the bonnet down firmly and check that step 5 finished. |
| It plays when you hang up, not when you lift | You have the other pair of switch wires. Use B1 and B2. |
| It never plays | Run `journalctl -u phone -n 20`. "Playing" should appear when you lift the handset. |
| Loud pops around each quote | Run `systemctl status silence`. It should say **active**. |
| Changes disappear after a restart | The card is locked. Run `sudo movie-phone unlock` first. |
