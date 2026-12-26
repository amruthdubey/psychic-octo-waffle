# Jarvis

A voice assistant that runs on your own computer. You talk, it talks back, and it can open apps and websites, search the web, set timers, work with files, run commands and remember things about you. Claude does the thinking.

## Start it

Double-click the file for your computer. The first start takes a few minutes: it installs [uv](https://docs.astral.sh/uv), which fetches Python and everything else, and downloads the natural voices (about 350 MB).

- **Windows:** `Start Jarvis (Windows).bat`. If Windows warns you, choose More info, then Run anyway.
- **Mac:** `Start Jarvis (Mac).command`. If macOS blocks it, open System Settings, Privacy & Security, and choose Open Anyway.
- **Linux:** run `./start-jarvis-linux.sh`.

It asks once for a Claude API key, which you create at https://platform.claude.com/keys/api-keys. The API is a separate, pay-as-you-go account from a claude.ai plan. The key is saved in `~/.jarvis/api-key`, readable only by you. If you use `ant auth login` or set `ANTHROPIC_API_KEY`, that is used instead.

To start it by hand with your own Python 3.12 or 3.13: `pip install -r requirements.txt`, then `python jarvis.py`.

A page opens. Allow the microphone, tap the dial and speak. If your default browser is another one, copy the address from the terminal into Chrome, Edge or Safari.

## Use

- **Tap the dial** (or press Space) to say one thing.
- **Choose who you talk to:** Ace (warm, fiery, loyal), Venom (gruff, dark humour), Vecna (slow, cold) or Jarvis (calm, dry). Pick one from the menu, or just start with their name: "Ace, ...". Each keeps its own voice, chosen from the menu. "Ace", "Venom-style", "Vecna-style" and "Natural British" are made on your computer by [Kokoro](https://github.com/thewh1teagle/kokoro-onnx), a free voice model, plus this project's own effects. They are inspired by the characters, not copies of the actors.
- **Tick "Listen for ..."** for hands-free: "Ace, what's the weather?" After it answers you have eight seconds to follow up without the name.
- **Interrupt** by tapping the dial or pressing Esc.
- **Approve or decline** by voice or button. Running a command, reading a file and writing a file always ask first and show exactly what will happen.

Timers live in the page, so keep it open.

## Use it from your phone

Your phone becomes a remote for the Jarvis on your computer, at home or away. The computer has to be on, awake and running Jarvis.

1. Install the free [Tailscale](https://tailscale.com/download) app on the computer and the phone, and sign in to both with the same account. It is a private link between your own devices; nothing is put on the public internet.
2. On the computer, double-click `Start Jarvis with phone` (or run `python jarvis.py --phone`). The first time, Tailscale may print a link to turn on HTTPS; open it and approve.
3. Scan the code with the phone's camera. Open it in Chrome on Android or Safari on iPhone, allow the microphone and tap the dial. Bookmark the page; the phone stays paired.

On the phone, websites appear as a button to tap. Apps, files and commands still act on the computer. Tapping the dial works better than hands-free, and phones pause timers when the screen locks.

Lost the phone? Remove it in Tailscale, delete `~/.jarvis/phone-token` and restart Jarvis. HTTPS puts the computer's Tailscale name, not its contents, in a public certificate log.

## Privacy

- What you say, and any file or command output you approve, goes to the Claude API.
- Chrome, Edge and Safari may send microphone audio to their maker's speech service. With "Listen for ..." ticked, that means everything the microphone hears while the page is open.
- Remembered facts are kept in `~/.jarvis/memory.json`. Delete the file to clear them.
- The program only accepts requests from the page it opened on this computer and, with `--phone`, from a phone holding the code.
- Say no to any command you don't understand: an approved command can do anything you can.

## Settings

Set these as environment variables: `JARVIS_MODEL` (default `claude-opus-5-6`), `JARVIS_EFFORT` (`low`, `medium` or `high`; higher thinks longer), `JARVIS_PORT` (8765).

## Test

`python -m unittest test_jarvis` (needs Python 3.11 or newer, on macOS or Linux; no API key).
