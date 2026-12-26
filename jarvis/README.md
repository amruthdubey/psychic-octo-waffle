# Jarvis

A voice assistant that runs on your own computer. You talk, it talks back, and it can open apps and websites, search the web, set timers, work with files, run commands and remember things about you. Claude does the thinking.

## Set up

1. Install [Python](https://www.python.org/downloads/) 3.10 or newer, and use Chrome, Edge or Safari.
2. In a terminal, from this folder:

   ```
   pip install -r requirements.txt
   ```

3. Sign in to the Claude API. It is a separate, pay-as-you-go account from a claude.ai plan.

   ```
   ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
   ```

   To use a key instead, create one at https://platform.claude.com/keys/api-keys, then run `export ANTHROPIC_API_KEY=...` on macOS or Linux, or `$env:ANTHROPIC_API_KEY="..."` in PowerShell.

4. Start it:

   ```
   python jarvis.py
   ```

A page opens. Allow the microphone, tap the dial and speak. If your default browser is another one, copy the address from the terminal into Chrome, Edge or Safari.

## Use

- **Tap the dial** (or press Space) to say one thing.
- **Choose who you talk to:** Jarvis (calm, dry) or Ace (deep, powerful, commanding). Pick one from the menu, or just start with "Ace, ..." or "Jarvis, ...". Each keeps its own voice, chosen from the menu. Ace's "Deep demon" voice is made on your computer from its built-in speech; on Linux it needs `espeak-ng`.
- **Tick "Listen for ..."** for hands-free: "Ace, what's the weather?" After it answers you have eight seconds to follow up without the name.
- **Interrupt** by tapping the dial or pressing Esc.
- **Approve or decline** by voice or button. Running a command, reading a file and writing a file always ask first and show exactly what will happen.

Timers live in the page, so keep it open.

## Privacy

- What you say, and any file or command output you approve, goes to the Claude API.
- Chrome, Edge and Safari may send microphone audio to their maker's speech service. With "Listen for ..." ticked, that means everything the microphone hears while the page is open.
- Remembered facts are kept in `~/.jarvis/memory.json`. Delete the file to clear them.
- The program only accepts requests from this computer, and only from the page it opened.
- Say no to any command you don't understand: an approved command can do anything you can.

## Settings

Set these as environment variables: `JARVIS_MODEL` (default `claude-opus-5-6`), `JARVIS_EFFORT` (`low`, `medium` or `high`; higher thinks longer), `JARVIS_PORT` (8765).

## Test

`python -m unittest test_jarvis` (needs Python 3.11 or newer, on macOS or Linux; no API key).
