# The Roaring Wires

An old-style telephone that quotes old movies. Lift the handset and a voice reads you a line from a film of the 1930s, 40s or 50s, then tells you which film it was. Hang up, lift again, and you get another one.

![The finished phone](docs/images/finished-phone.jpg)

Inside is a Raspberry Pi Zero WH and a small amplifier. It works with no internet, and nothing is sent anywhere.

## Start here

| I want to | Go to |
| --- | --- |
| Use the phone, or add more quotes to it | [Owner's guide](docs/owners-guide.md) |
| Build one | [Parts list](docs/parts-list.md), then the [build guide](docs/build-guide.md) |

## What's in this repository

| Folder | What it holds |
| --- | --- |
| `MoviePhone/` | The kit for a Mac or PC: finds quotes, records them, and copies them to the phone |
| `pi/` | The scripts that set up the Raspberry Pi |
| `docs/` | The guides and drawings |

## How it works

- **The phone** runs `pi/phone.py`. It watches the hook switch, plays a random recording when the handset is lifted, and stops when you hang up. Every quote plays once before any repeats.
- **The quotes** come from Wikiquote. `movie_quotes.py find` collects them into a text file for you to read and edit.
- **The voices** are seven Kokoro AI voices that run on your own computer. No account or subscription is needed.
- **The phone makes its own Wi-Fi network,** called MoviePhone, so you can add quotes without giving it your home Wi-Fi password.
- **The memory card is locked** in normal use, so pulling the plug can't damage it.

## Safety

Never connect a modified phone to a telephone line. The computer inside could be damaged.

## Credits

- Inspired by Whispering Wires, by Rootkid (Théo Champion)
- Quotes from [Wikiquote](https://en.wikiquote.org), text under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The words belong to the films' writers and studios.
- Voices: [Kokoro](https://github.com/thewh1teagle/kokoro-onnx), model under Apache 2.0
- Built with help from Claude

## License

The scripts, guides and drawings are free to use under the [MIT License](LICENSE). It does not cover the movie quotes in `MoviePhone/all-quotes.txt`, which come from Wikiquote and belong to their own rights holders (see Credits).
