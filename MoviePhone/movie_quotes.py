# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["kokoro-onnx==0.7.0", "onnxruntime<1.24; sys_platform == 'darwin' and platform_machine == 'x86_64'", "imageio-ffmpeg", "certifi"]
# ///
"""The Movie Phone: find old movie quotes and record them.

  uv run movie_quotes.py find 200     find 200 new quotes and put them in new-quotes.txt
  uv run movie_quotes.py record       record every line in new-quotes.txt
"""
import argparse, html, json, os, random, re, ssl, subprocess, sys, time
import urllib.error, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
NEW, ALL = HERE / "new-quotes.txt", HERE / "all-quotes.txt"
RECORDINGS, ENGINE = HERE / "recordings", HERE / "voice-engine"
WIKI = os.environ.get("MOVIE_PHONE_WIKI", "https://en.wikiquote.org/w/api.php")
MODELS = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
MEN = ["bm_george", "bm_fable", "bm_lewis", "am_michael"]
WOMEN = ["bf_emma", "bf_isabella", "af_heart"]
NAMES = {v.split("_")[1]: v for v in MEN + WOMEN}
SKIP = re.compile(r"dialog|tagline|cast|about|link|see also|reference|note|source|crew|trivia|song|lyric", re.I)
HEADER = """# One quote per line:   the quote | Film (year)
# Delete any line you don't want. Add your own in the same style.
# To choose the voice, add  | man  or  | woman  or a name:
# George, Fable, Lewis, Michael, Emma, Isabella, Heart
"""

def web(url):
    import certifi
    req = urllib.request.Request(url, headers={"User-Agent": "MoviePhone/1.0 (personal hobby project)"})
    return urllib.request.urlopen(req, timeout=60, context=ssl.create_default_context(cafile=certifi.where()))

def key(q):
    return re.sub(r"[^a-z0-9]+", "", q.lower())

def rows(path):
    """Each line as a list of its parts, without blank lines and # notes."""
    if not path.exists():
        return []
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "cp1252", "replace")
    return [[c.strip() for c in l.split("|")] for l in text.splitlines()
            if l.strip() and not l.lstrip().startswith("#")]

# ---------------------------------------------------------------- finding

def api(params):
    url = WIKI + "?" + urllib.parse.urlencode(params)
    for attempt in range(6):
        wait = 5 * 2 ** attempt
        try:
            with web(url) as r:
                data = json.load(r)
            if "error" not in data:
                return data
            problem = data["error"].get("info", "error")
        except urllib.error.HTTPError as e:
            problem = f"HTTP {e.code}"
            after = e.headers.get("Retry-After", "")
            wait = max(wait, int(after)) if after.isdigit() else wait
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError) as e:
            problem = str(e)
        if attempt < 5:
            time.sleep(min(wait, 120) * float(os.environ.get("MOVIE_PHONE_PAUSE", 1)))
    raise RuntimeError(problem)

def films(category):
    base = dict(action="query", format="json", formatversion=2, generator="categorymembers",
                gcmtitle="Category:" + category, gcmnamespace=0, gcmlimit=50,
                prop="revisions", rvprop="content", rvslots="main", maxlag=5)
    found, more = {}, {}
    while True:
        data = api({**base, **more})
        for p in data.get("query", {}).get("pages", []):
            if p.get("revisions"):
                found[p["title"]] = p["revisions"][0]["slots"]["main"]["content"]
        more = data.get("continue")
        if not more:
            return found
        time.sleep(2 * float(os.environ.get("MOVIE_PHONE_PAUSE", 1)))

def clean(t):
    t = re.sub(r"<!--.*?-->|<ref[^>]*/>|<ref.*?</ref>", "", t, flags=re.S)
    t = re.sub(r"<br\s*/?>", " ", t)
    t = re.sub(r"<[^>]+>", "", t)
    while re.search(r"\{\{[^{}]*\}\}", t):
        t = re.sub(r"\{\{[^{}]*\}\}", "", t)
    t = re.sub(r"'{2,5}", "", t)
    t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[https?://\S+\s*([^\]]*)\]", r"\1", t)
    t = re.sub(r"\[[^\]]*\]|\([^)]*\)", "", t)
    t = re.sub(r"\s+", " ", html.unescape(t)).strip()
    return re.sub(r"\s+([,.!?])", r"\1", t)

def quotes(text):
    ok, out = False, []
    for line in text.splitlines():
        head = re.match(r"==([^=].*?)==\s*$", line)
        if head:
            ok = not SKIP.search(head[1])
        elif ok and re.match(r"\*[^*:#]", line):
            q = re.sub(r"^[\s:\-]+", "", clean(line[1:])).strip('"\u201c\u201d ')
            if 20 <= len(q) <= 220 and len(q.split()) >= 4 and q[-1] in ".!?\u2026" \
               and not re.match(r"[A-Z][\w.' ]{0,25}:", q) and not re.search(r"[{}\[\]|]", q):
                out.append(q)
    return out

def find(count, first, last, per_film):
    if first > last:
        sys.exit("The first year must come before the last year.")
    waiting = rows(NEW)
    seen = {key(r[1]) for r in rows(ALL) if len(r) > 1} | {key(r[0]) for r in waiting}
    pool, skipped = {}, []
    print(f"Looking through films from {first} to {last}. This takes several minutes.")
    for year in range(first, last + 1):
        pages = {}
        for kind in ("English-language", "American", "British"):
            try:
                pages.update(films(f"{year} {kind} films"))
            except RuntimeError as e:
                skipped.append(year); print(f"{year}: could not read the {kind} films ({e})")
            time.sleep(2 * float(os.environ.get("MOVIE_PHONE_PAUSE", 1)))
        n = 0
        for title, text in pages.items():
            qs = [q for q in dict.fromkeys(quotes(text)) if key(q) not in seen]
            name = re.sub(r"\s*\([^)]*\)$", "", title)
            for q in random.sample(qs, min(per_film, len(qs))):
                seen.add(key(q)); pool.setdefault(year // 10, []).append((q, f"{name} ({year})")); n += 1
        print(f"{year}: {len(pages)} films, {n} new quotes")
    total = sum(map(len, pool.values()))
    if not total:
        sys.exit("No new quotes found. Check that you are online, then try again."
                 if skipped else "No new quotes left in those years. Try other years, or a bigger --per-film number.")
    decades = list(pool.values()); picked = []
    for d in decades:
        random.shuffle(d)
    while len(picked) < count and any(decades):
        picked += [d.pop() for d in decades if d]
    picked = picked[:count]
    random.shuffle(picked)
    NEW.write_text(HEADER + "".join(" | ".join(r) + "\n" for r in waiting)
                   + "".join(f"{q} | {f}\n" for q, f in picked), encoding="utf-8")
    print(f"\nFound {total} new quotes and put {len(picked)} in new-quotes.txt.")
    if total < count:
        print("That is every one it could find with these settings.")
    if skipped:
        print("Some lists could not be read:", ", ".join(map(str, sorted(set(skipped)))) + ". Run find again later for more.")
    print("Next: open new-quotes.txt, read it through, and delete anything you don't want.")

# -------------------------------------------------------------- recording

ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
        "sixteen seventeen eighteen nineteen").split()
TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()

def two(n):
    return ONES[n] if n < 20 else TENS[n // 10] + (" " + ONES[n % 10] if n % 10 else "")

def say_year(y):
    a, b = divmod(int(y), 100)
    if a == 20 and b < 10:
        return "two thousand" + (" " + ONES[b] if b else "")
    return two(a) + (" hundred" if b == 0 else " oh " + ONES[b] if b < 10 else " " + two(b))

KEEP = {"FBI", "TV", "T", "I", "A", "B", "X", "Q", "G", "CIA", "USA", "UFO", "II", "III"}

def tidy(t):
    t = t.replace("\u2019", "'").replace("\u2018", "'").replace("\u2026", "...")
    t = re.sub(r'^[\s:\-"]+', "", t)
    t = re.sub(r'["\u201c\u201d]', "", t)
    t = re.sub(r"\b[A-Z]{2,}\b", lambda m: m[0] if m[0] in KEEP else m[0].capitalize(), t)
    t = re.sub(r"\s*(--|\u2014|\u2013)\s*", ", ", t)
    t = re.sub(r"(\w) - (\w)", r"\1, \2", t)
    t = re.sub(r"\.{3,}\s*(?=\w)", "... ", t)
    t = re.sub(r"([!?])\1+", r"\1", t)
    for a, b in (("Mrs.", "Missus"), ("Mr.", "Mister"), ("Dr.", "Doctor")):
        t = re.sub(r"\b" + re.escape(a), b, t)
    t = re.sub(r"\bSt\.(?= [A-Z])", "Saint", t)
    t = re.sub(r"([,.!?])(\s*,)+", r"\1", t)
    return re.sub(r"\s+", " ", t).strip()

def film_words(film):
    m = re.match(r"(.*?)\s*\((\d{4})\)$", film)
    return f"{tidy(m[1])}. {say_year(m[2])}." if m else tidy(film).rstrip(".") + "." if film else ""

def slug(t):
    return re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_")[:60] or "quote"

def fetch(name, size):
    path = ENGINE / name
    if path.exists():
        return path
    ENGINE.mkdir(exist_ok=True)
    part = path.with_suffix(".part")
    print(f"Downloading {name} ({size} MB, this happens only once)")
    with web(MODELS + name) as r, open(part, "wb") as f:
        want, got = int(r.headers.get("Content-Length") or 0), 0
        while block := r.read(1 << 20):
            f.write(block); got += len(block)
            print(f"\r  {got // 1_000_000} MB", end="", flush=True)
    print()
    if want and got != want:
        sys.exit("The download stopped early. Run the same command again.")
    part.replace(path)
    return path

def record():
    todo, bad, known = [], [], rows(ALL)
    done = {key(r[1]) for r in known if len(r) > 1 and r[-1].lower() != "removed"}
    for r in rows(NEW):
        film, voice = (r + ["", ""])[1:3]
        voice = voice.lower()
        if voice and voice not in NAMES and voice not in ("man", "woman"):
            bad.append(f'"{r[0][:50]}": I don\'t know the voice "{voice}"')
        elif key(r[0]) and key(r[0]) not in done:
            done.add(key(r[0])); todo.append((r[0], film, voice))
    if bad:
        sys.exit("Fix these lines in new-quotes.txt, save it, and run record again:\n  " + "\n  ".join(bad))
    if not todo:
        sys.exit("Nothing new to record. Add lines to new-quotes.txt first (or run find).")
    import imageio_ffmpeg, numpy as np
    model, voices = fetch("kokoro-v1.0.onnx", 326), fetch("voices-v1.0.bin", 28)
    from kokoro_onnx import Kokoro
    engine, ffmpeg = Kokoro(str(model), str(voices)), imageio_ffmpeg.get_ffmpeg_exe()
    RECORDINGS.mkdir(exist_ok=True)

    def level(a):
        a = np.asarray(a, dtype=np.float32); f = np.abs(a); act = a[f > f.max() * .05]
        return np.tanh(a / np.sqrt(np.mean(act ** 2)) * .168)

    number = max([int(r[0]) for r in known if r[0].isdigit()] or [0])
    used, failed, began = {v: 0 for v in NAMES.values()}, [], time.time()
    for n, (quote, film, voice) in enumerate(todo, 1):
        pool = MEN if voice == "man" else WOMEN if voice == "woman" else [NAMES[voice]] if voice else MEN + WOMEN
        v = random.choice([p for p in pool if used[p] == min(used[q] for q in pool)])
        used[v] += 1
        lang = "en-gb" if v[0] == "b" else "en-us"
        out = RECORDINGS / f"quote_{number + 1:04d}_{slug(film or quote)}.mp3"
        try:
            a, rate = engine.create(tidy(quote), voice=v, speed=.95, lang=lang)
            gap = lambda s: np.zeros(int(s * rate), dtype=np.float32)
            parts = [gap(.25), level(a)]
            if film:
                b, _ = engine.create(film_words(film), voice=v, speed=.95, lang=lang)
                parts += [gap(1.3), level(b) * .85]
            sound = np.concatenate(parts + [gap(.35)]).astype("<f4").tobytes()
            subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(rate), "-ac", "1", "-i", "-",
                            "-af", "highpass=f=110", "-ar", "44100", "-b:a", "96k", str(out)], input=sound, check=True)
        except Exception as e:
            failed.append((quote, film, voice)); out.unlink(missing_ok=True)
            print(f"\n  Could not record \"{quote[:50]}\" ({e})"); continue
        number += 1
        with open(ALL, "a", encoding="utf-8") as f:
            f.write(f"{number} | {quote} | {film}\n")
        left = (time.time() - began) / n * (len(todo) - n)
        print(f"\r{n} of {len(todo)} recorded, about {left / 60:.0f} min left   ", end="", flush=True)
    NEW.write_text(HEADER + "".join(" | ".join(x for x in r if x) + "\n" for r in failed), encoding="utf-8")
    print(f"\nDone: {len(todo) - len(failed)} recordings are in the recordings folder."
          + (f" {len(failed)} failed and are still in new-quotes.txt." if failed else ""))
    print("Next: play a few to check them, then send them to the phone.")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="step", required=True)
    f = s.add_parser("find")
    f.add_argument("count", type=int, nargs="?", default=200)
    f.add_argument("--from", dest="first", type=int, default=1930)
    f.add_argument("--to", dest="last", type=int, default=1959)
    f.add_argument("--per-film", type=int, default=10)
    s.add_parser("record")
    a = p.parse_args()
    try:
        find(a.count, a.first, a.last, a.per_film) if a.step == "find" else record()
    except KeyboardInterrupt:
        sys.exit("\nStopped. Run the same command again to carry on.")
