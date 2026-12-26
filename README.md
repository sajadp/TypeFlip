# TypeFlip

<a href="https://sajadp.github.io/TypeFlip/watch.html"><img src="docs/preview.gif" width="100%" alt="Select sghl and press Ctrl + Space to get سلام"></a>

[⛶ Watch full screen](https://sajadp.github.io/TypeFlip/watch.html) · [▶ تماشای ویدیوی فارسی · ۱۶ ثانیه](https://sajadp.github.io/TypeFlip/TypeFlip-Reel-FA.mp4) · [Download for Windows](https://github.com/sajadp/TypeFlip/releases/download/v1.2.1/TypeFlip-1.2.1.exe)

[فارسی](README.fa.md) · [15-second demo](https://sajadp.github.io/TypeFlip/demo.mp4) · [Release notes](https://github.com/sajadp/TypeFlip/releases/tag/v1.2.1)

Typed `sghl` while the English keyboard was active? Select it, release **Ctrl + Space**, and TypeFlip replaces it with **سلام**. It maps physical keys between layouts. It does not translate sentences.

## Start here

1. Download the portable EXE on Windows 10 or 11 x64. Exit any older copy from the tray first. The binary is unsigned. Check the SHA-256 against the release before running.
2. Choose **Persian**, **Persian Standard**, **Arabic 101** or **Russian**. Each pairs with English. Try the preview to confirm your layout. The default interface is Persian. For English, open تنظیمات and enable English interface.
3. Select editable text, press the shortcut and stay in the same field until the result appears. Use Ctrl + Z immediately in the destination editor to undo if supported.

The shortcut can be changed from the drop-down. Closing the window hides it in the tray. Pause, exit or enable hidden startup from the app.

## Conversion modes

- **Smart** skips common words, numbers and patterns such as links, email addresses and backtick-delimited code. Heuristics can miss valid words.
- **Full** infers the direction per whitespace-delimited token without smart exclusions.
- **From English / To English** force a direction. Turn off accidental capital correction when reproducing Shift combinations.

## Compatibility and limits

The v1.2.1 EXE was tested with a short selection in a Word document, the Excel formula bar while editing A1, a local Chrome textarea and Telegram Desktop search. Both directions worked for the Persian example. Whole worksheets, protected documents, mixed formatting and chat message composition were outside those checks.

TypeFlip can use Word automation, UI Automation or temporary clipboard changes. Some clipboard formats and large items are unsupported. Plain text paste can change formatting. Avoid terminals, password fields and editors that copy a whole line when nothing is selected. See [Privacy](PRIVACY.md).

## Build and verify

Use a fresh Windows x64 environment with Python 3.14. Run from the repository root in PowerShell.

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -c "from comtypes.client import GetModule; GetModule('UIAutomationCore.dll')"
python -m unittest discover -s tests -v
python tests/isolated_win.py
python tests/native_event.py
.\build.bat
~~~

The build uses TypeFlip.spec and creates dist/TypeFlip-1.2.1.exe. The installer script in dist is optional and expects the EXE beside it. The experimental Firefox popup in extension has a separate version and fewer conversion rules. Run the desktop app from source with python main.py.

## Project

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Sajad Parvaneh AI Studio](https://sajadparvaneh.ir/typeflip/)

Copyright 2026 Sajad Parvaneh AI Studio. TypeFlip is licensed under [GPL-3.0-only](LICENSE). See [third-party components](THIRD_PARTY.md).
