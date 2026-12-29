THE MOVIE PHONE KIT

The owner's guide has every step. This is the short version.

Open Terminal (Mac) or PowerShell (Windows) in this folder, then:

  uv run movie_quotes.py find 200     find new quotes (needs the internet)
  (read new-quotes.txt and delete what you don't want)
  uv run movie_quotes.py record       record them

Join the Wi-Fi network called MoviePhone, then:

  uv run movie_phone.py unlock        allow changes, wait 3 min, rejoin MoviePhone
  uv run movie_phone.py send          copy the new recordings
  uv run movie_phone.py lock          protect the phone again
  uv run movie_phone.py check         see how many quotes are on it
  uv run movie_phone.py home-wifi     add your home Wi-Fi to the phone (optional)

Never plug the phone into a telephone wall jack.

Quotes: Wikiquote (CC BY-SA). Voices: Kokoro (Apache 2.0).
