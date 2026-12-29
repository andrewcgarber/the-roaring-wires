# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""The Movie Phone: talk to the phone over its own Wi-Fi.

  uv run movie_phone.py check             see that everything is working
  uv run movie_phone.py unlock            allow changes (the phone restarts)
  uv run movie_phone.py send              copy new recordings to the phone
  uv run movie_phone.py volume 70         set the volume, 0 to 100
  uv run movie_phone.py remove 281 267    take quotes off the phone by number
  uv run movie_phone.py home-wifi         add your home Wi-Fi to the phone (optional)
  uv run movie_phone.py lock              protect the phone again (it restarts)
"""
import re, socket, subprocess, sys, tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECORDINGS, SENT, ALL = HERE / "recordings", HERE / "sent", HERE / "all-quotes.txt"
NAME = HERE / "username.txt"      # the phone's username, saved the first time you are asked
WIFI = "MoviePhone"
PLACES = ["10.42.0.1", "phone.local"]
LOCKED = "LOCKED: the phone is protected, so changes would be lost.\nRun the unlock command first, then try again."

def place():
    for host in PLACES:
        try:
            with socket.create_connection((host, 22), timeout=6) as s:
                s.settimeout(6)
                if s.recv(4) == b"SSH-":
                    return host
        except OSError:
            pass
    sys.exit(f'I can\'t reach the phone. Check that it has been plugged in for 3 minutes and that\n'
             f'this computer is on the Wi-Fi network called "{WIFI}" (or on your home Wi-Fi,\n'
             f'if you added that to the phone), then try again.')

def username():
    name = NAME.read_text(encoding="utf-8-sig").strip() if NAME.exists() else ""
    while not re.fullmatch(r"[a-z_][a-z0-9_-]*", name):
        name = input("What is the phone's username? (You only need to type this once.) ").strip()
    NAME.write_text(name + "\n", encoding="utf-8")
    return name

def ssh(command, screen=False):
    user = username()
    host = place()
    print("Type the phone's password when asked. Nothing shows as you type; that is normal.")
    return ["ssh", *(["-t"] if screen else []), "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=15",
            f"{user}@{host}", command]

def run(command):
    return subprocess.run(ssh(command, screen=True)).returncode

def send():
    files = sorted(f for f in RECORDINGS.glob("*") if f.suffix.lower() in (".mp3", ".wav") and f.name[0] != ".") \
        if RECORDINGS.exists() else []
    if not files:
        sys.exit("There is nothing in the recordings folder to send. Run the record step first.")
    print(f"Sending {len(files)} recordings.")
    p = subprocess.Popen(ssh("movie-phone receive"), stdin=subprocess.PIPE)
    try:
        with tarfile.open(fileobj=p.stdin, mode="w|", format=tarfile.GNU_FORMAT) as t:
            for n, f in enumerate(files, 1):
                info = tarfile.TarInfo(f.name); info.size = f.stat().st_size; info.mode = 0o644
                info.mtime = int(f.stat().st_mtime)
                with open(f, "rb") as h:
                    t.addfile(info, h)
                if n % 25 == 0:
                    print(f"\r{n} of {len(files)}", end="", flush=True)
        p.stdin.close()
    except OSError:
        pass
    code = p.wait()
    if code == 9:
        sys.exit("\n" + LOCKED)
    if code:
        sys.exit("\nThe copy did not finish. Nothing on your computer was changed, so run send again.")
    SENT.mkdir(exist_ok=True)
    for f in files:
        f.replace(SENT / f.name)
    print("\nAll copied. Your own copies are now in the folder called sent.\nNext: run the lock command.")

def remove(numbers):
    if not numbers or not all(n.isdigit() for n in numbers):
        sys.exit("Give the numbers to remove, for example:  uv run movie_phone.py remove 281 267")
    code = run("movie-phone remove " + " ".join(numbers))
    if code == 9:
        sys.exit(LOCKED)
    if code:
        sys.exit("That did not work. Nothing was changed in all-quotes.txt.")
    if ALL.exists():
        out = []
        for line in ALL.read_text(encoding="utf-8-sig").splitlines():
            first = line.split("|")[0].strip()
            if first in {str(int(n)) for n in numbers} and not line.rstrip().endswith("| removed"):
                line = line.rstrip() + " | removed"
            out.append(line)
        ALL.write_text("\n".join(out) + "\n", encoding="utf-8")

def main(a):
    step = a[0] if a else ""
    if step == "check":
        code = run("movie-phone check")
    elif step in ("unlock", "lock"):
        code = run(f"sudo movie-phone {step}")
        if code in (0, 255):      # 255: the phone closed the line because it restarted
            print(f'\nIf it said "Restarting", wait 3 minutes, then join the "{WIFI}" Wi-Fi again\n(or your home Wi-Fi, if you added that to the phone).')
            code = 0
    elif step == "volume" and len(a) == 2 and a[1].rstrip("%").isdigit() and int(a[1].rstrip("%")) <= 100:
        code = run(f"sudo movie-phone volume {a[1].rstrip('%')}")
        if code == 9:
            sys.exit(LOCKED)
    elif step == "home-wifi":
        code = run("sudo movie-phone home-wifi")
        if code == 9:
            sys.exit(LOCKED)
    elif step == "send":
        return send()
    elif step == "remove":
        return remove(a[1:])
    else:
        sys.exit(__doc__)
    if code:
        sys.exit("That did not work. Read the message above, then try again.")

if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except KeyboardInterrupt:
        sys.exit("\nStopped.")
