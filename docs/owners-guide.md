# The Movie Phone: owner’s guide

Lift the handset and a voice reads you a line from a film of the 1930s, 40s or 50s, then tells you which film it was. Every quote plays once before any repeats.

## Using the phone

1. Plug the power cable, with its adapter, into any normal wall power outlet. **Never connect a telephone line to the socket marked LINE.** There is a small computer inside, and a phone line could damage it.
2. Wait about 2 minutes while it starts up.
3. Lift the handset and listen.
4. Hang up to stop. Lift again for another quote.

To turn it off, pull the plug. The buttons on the dial are only for show.

The phone needs no internet and no account. You can enjoy it for years without reading any further. The rest of this guide is for when you want more quotes.

## How adding quotes works

Your computer finds and records the new quotes, then copies them to the phone. You never need to open the phone, and you never need to connect it to your home Wi-Fi: it makes its own small network, called **MoviePhone**, that your computer joins for a few minutes.

1. **Find** quotes online with your computer.
2. **Read** the list and delete the ones you don’t like.
3. **Record** them in the same seven voices the phone uses now.
4. **Join** the MoviePhone Wi-Fi and **copy** them over.

You need:

| What | Details |
| --- | --- |
| A computer | A Mac or a Windows 10 or 11 PC, with about 2 GB of free space |
| The MoviePhone folder | The [MoviePhone](../MoviePhone) folder in this repository (green **Code** button, then **Download ZIP**) |
| The Wi-Fi password | On the card that came with the phone |
| The phone’s login | On the same card: a username and a password |

The phone has room for tens of thousands of quotes, so space is not a worry.

## Set up your computer (once)

You will type a few short commands into a plain text window. Type or paste each one exactly, then press **Enter** (or **Return**).

### On a Mac

1. Double-click the downloaded zip to unzip it, open it, then drag the **MoviePhone** folder to your Desktop.
2. Press **Command + Space**, type `Terminal`, and press **Return**. A text window opens.
3. Paste this line and press **Return**. It installs a free helper called uv, which runs the kit:

```
curl -LsSf https://astral.sh/uv/install.sh | sh
```

4. Close Terminal and open it again, so it notices the new helper.

### On a Windows PC

1. Right-click the downloaded zip, choose **Extract All**, and open the result until you see a folder called **MoviePhone** with files such as `movie_quotes.py` inside. Drag that folder to your Desktop.
2. Click **Start**, type `PowerShell`, and open **Windows PowerShell**.
3. Paste this line and press **Enter**:

```
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

4. Close PowerShell.

### Open the window in the right folder

Do this **every time** you use the kit. The commands only work from inside the MoviePhone folder.

- **Mac:** open Terminal, type `cd` and a space, drag the MoviePhone folder from your Desktop into the window, and press **Return**. If your Mac asks to let Terminal use your Desktop, click **Allow**.
- **Windows:** open the MoviePhone folder, click the address bar at the top, type `powershell`, and press **Enter**.

## Find and record new quotes

Stay on your normal Wi-Fi for this part. For your first try, ask for 20 quotes, so you can learn the steps quickly.

### Step 1: Find quotes

```
uv run movie_quotes.py find 20
```

It reads the film pages on Wikiquote, one year at a time, and takes several minutes. It skips every quote you already have.

Change the number to ask for more:

| To get | Type |
| --- | --- |
| 1,000 new quotes | `uv run movie_quotes.py find 1000` |
| Only the 1940s | `uv run movie_quotes.py find 200 --from 1940 --to 1949` |
| Films from the 1960s and 70s | `uv run movie_quotes.py find 500 --from 1960 --to 1979` |
| As many lines as possible from each film | `uv run movie_quotes.py find 3000 --per-film 100` |

Wikiquote has a limited supply for each decade. If it finds fewer than you asked for, it tells you so. Use more years or a bigger `--per-film` number, or add your own.

### Step 2: Read the list

Open **new-quotes.txt** in the MoviePhone folder. Each line is one quote, then the film and year:

```
Here's looking at you, kid. | Casablanca (1942)
```

- **Remove a quote:** delete its whole line. Do read them all. Films of that era sometimes contain slurs or cruel jokes, and the kit cannot spot them for you.
- **Add your own:** type a new line in the same style. The `|` key is usually above **Enter**.
- **Choose the voice:** add another `|` and then `man`, `woman`, or a name: George, Fable, Lewis, Michael, Emma, Isabella or Heart. Without this, the kit picks one for you.

```
After all, tomorrow is another day! | Gone with the Wind (1939) | woman
```

Save the file and close it.

### Step 3: Record them

```
uv run movie_quotes.py record
```

The first time, it downloads the voices (about 350 MB). After that, allow a few seconds for each quote: 20 take a minute or two, and 1,000 can take an hour or more. The window shows the time left. Keep the computer awake, and plugged in for a big batch.

You can stop with **Control + C**. Run the same command again to carry on where it stopped.

### Step 4: Listen

Open the **recordings** folder and play a few. If you don’t like one, delete the file and it will not be copied to the phone.

## Copy them to the phone

The phone is normally locked, so that pulling the plug can never damage it. You unlock it, copy the quotes, and lock it again. It restarts after the unlock and after the lock.

### Step 1: Join the phone’s Wi-Fi

1. Plug the phone in and wait 3 minutes.
2. Open the Wi-Fi menu on your computer and choose **MoviePhone**.
3. Type the Wi-Fi password from your card.

Your computer will say there is no internet. That is correct. If Windows or your Mac offers to switch networks, say no.

### Step 2: Unlock the phone

```
uv run movie_phone.py unlock
```

The first time, it asks for the phone’s username. Type the one from your card. When it asks for a password, type the phone’s password from your card and press **Enter**. Nothing appears as you type, which is normal. It may ask a second time.

The phone restarts. Wait 3 minutes, then **join the MoviePhone Wi-Fi again**.

### Step 3: Copy the recordings

```
uv run movie_phone.py send
```

Type the phone’s password again. When it finishes, it shows how many quotes are now on the phone. Your computer keeps its own copies in a folder called **sent**.

### Step 4: Lock the phone

```
uv run movie_phone.py lock
```

The phone restarts once more. **Don’t skip this step or pull the plug before it.** Wait 3 minutes, lift the handset, and enjoy. Then put your computer back on your normal Wi-Fi.

## Change the volume or remove a quote

Join the MoviePhone Wi-Fi and unlock the phone first, as in the section above. Lock it again when you finish.

**Volume:** give a number from 0 to 100, then lift the handset to test it. Small steps are best.

```
uv run movie_phone.py volume 70
```

**Remove quotes:** open **all-quotes.txt**, press **Command + F** (Mac) or **Ctrl + F** (Windows), and search for a few words. The number at the start of the line is the quote’s number. Give one number or several:

```
uv run movie_phone.py remove 281 267
```

**See how the phone is doing.** This works at any time, locked or unlocked:

```
uv run movie_phone.py check
```

## Put the phone on your home Wi-Fi (optional)

The phone plays and accepts new quotes without this. The benefit is convenience: your computer can stay on your normal Wi-Fi while you copy quotes over.

1. Join the MoviePhone Wi-Fi and unlock the phone, as in “Copy them to the phone”. Rejoin MoviePhone after it restarts.
2. Run this, and type the phone’s password when asked:

```
uv run movie_phone.py home-wifi
```

3. Type the name of your home Wi-Fi exactly as it appears on your computer, including capitals and spaces. Then type its password.
4. Lock the phone:

```
uv run movie_phone.py lock
```

5. Put your computer back on your home Wi-Fi, wait 3 minutes, and check that it worked:

```
uv run movie_phone.py check
```

From then on, skip every step that says to join MoviePhone.

- **The phone needs a 2.4 GHz network.** Most home routers have one. A 5 GHz-only network will not work.
- **If the name or password was wrong,** or you move house, the phone opens its MoviePhone Wi-Fi again after a few minutes. Join that and repeat these steps.
- **To make it forget your Wi-Fi,** unlock it, run `home-wifi` again, leave the name blank, and lock it.

## Log in to the phone directly (SSH)

You don’t need this for anything above. It is for people who want to look around inside the phone or change how it works.

1. Open Terminal (Mac) or PowerShell (Windows).
2. Type the line that matches the Wi-Fi your computer is on, with the username from your card in place of `yourusername`.

On your home Wi-Fi, after adding it to the phone:

```
ssh yourusername@phone.local
```

On the MoviePhone Wi-Fi:

```
ssh yourusername@10.42.0.1
```

3. The first time, it asks whether to continue connecting. Type `yes` and press **Enter**.
4. Type the phone’s password and press **Enter**. Nothing appears as you type.

You are in when the line starts with your username and `@phone`. Type `exit` to leave.

| On the phone | What it is |
| --- | --- |
| `~/audio` | The recordings. Any .mp3 or .wav file here can play. |
| `~/phone.py` | The program that plays a quote when the handset is lifted |
| `movie-phone` | Shows the phone’s own commands, such as `sudo movie-phone unlock` |

Changes only last if the phone is unlocked first. Lock it again when you finish.

## Restore the original quotes

To put a backup of the recordings back on the phone, move its .mp3 files into the **recordings** folder inside MoviePhone (create the folder if it isn’t there), and follow “Copy them to the phone”.

## If something goes wrong

| What you see | What to do |
| --- | --- |
| The handset is silent | Hang up, unplug the phone, plug it back in, and wait 3 minutes. |
| `uv` is not found | Close the window, open a new one, and try again. If that fails, repeat the uv step in the setup section. |
| `No such file or directory`, or the file can’t be found | The window is not in the MoviePhone folder. See “Open the window in the right folder”. |
| MoviePhone is not in the Wi-Fi list | Wait 3 minutes after plugging in, move closer, then turn your computer’s Wi-Fi off and on. |
| “I can’t reach the phone” | Your computer has probably gone back to your normal Wi-Fi. Join MoviePhone again. |
| “Permission denied” | The password was mistyped. Check it against your card. |
| “LOCKED” | Run the unlock command, wait 3 minutes, rejoin MoviePhone, and try again. |
| Some years could not be read while finding | Wikiquote was busy. Wait an hour and run find again. |
| “I don’t know the voice” | Check the spelling at the end of the line it names in new-quotes.txt. |
| A new quote sounds wrong | Remove it by number, then add the line to new-quotes.txt with the word spelled the way it sounds. |

For anything else, copy the message on the screen, paste it into Claude or a similar assistant along with this guide, and ask what to do next.

The quotes come from [Wikiquote](https://en.wikiquote.org), whose text is shared under the CC BY-SA license. The voices are Kokoro, a free voice engine.
