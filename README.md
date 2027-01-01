# TypeFlip — Fix text typed with the wrong keyboard layout on Windows

[![WinGet manifest merged](https://img.shields.io/badge/WinGet-manifest%20merged-0078D4)](https://github.com/microsoft/winget-pkgs/pull/518383)

TypeFlip 1.3.0 has been reviewed and merged into the [Microsoft Windows Package Manager community repository](https://github.com/microsoft/winget-pkgs/pull/518383). Once the WinGet catalog has synchronized, install it from PowerShell:

```powershell
winget install --id SajadParvaneh.TypeFlip --exact --source winget
```

If the package is not found yet, run `winget source update --name winget` and try again later. The direct download remains available.

<a href="https://sajadp.github.io/TypeFlip/watch.html"><img src="docs/preview.gif" width="100%" alt="Select sghl and press Ctrl + Space to get سلام"></a>

[⛶ Watch full screen](https://sajadp.github.io/TypeFlip/watch.html) · [▶ تماشای ویدیوی فارسی · ۱۶ ثانیه](https://sajadp.github.io/TypeFlip/TypeFlip-Reel-FA.mp4) · [Download for Windows](https://github.com/sajadp/TypeFlip/releases/download/v1.3.0/TypeFlip-1.3.0.exe)

[فارسی](README.fa.md) · [العربية](README.ar.md) · [Русский](README.ru.md) · [Türkçe](README.tr.md) · [TypeFlip product page](https://sajadparvaneh.ir/typeflip/) · [Release notes](https://github.com/sajadp/TypeFlip/releases/tag/v1.3.0)

[![GitHub release asset downloads](https://img.shields.io/github/downloads/sajadp/TypeFlip/total?label=release%20asset%20downloads)](https://github.com/sajadp/TypeFlip/releases) · [English website](https://sajadp.github.io/TypeFlip/) · [Discussions](https://github.com/sajadp/TypeFlip/discussions) · [Press kit](https://github.com/sajadp/TypeFlip/releases/download/v1.3.0/TypeFlip-1.3.0-Press-Kit.zip)

## Typed `sghl` instead of سلام?

TypeFlip is a free, open-source keyboard layout converter for Windows 10 and 11. Select the text you already typed, press **Ctrl + Space** and release both keys. TypeFlip uses the same key positions on the other layout to recover the intended text. It works locally and does not translate words.

## اصلاح متن تایپ‌شده با زبان اشتباه کیبورد در ویندوز

می‌خواستید بنویسید «ساعت چند میای؟» ولی کیبورد روی انگلیسی بود و `shuj ]kn ldhd?` تایپ شد؟ همان متن را انتخاب کنید و **Ctrl + Space** را بزنید. تایپ‌فلیپ متن را در همان کادر به فارسی برمی‌گرداند. اگر موقع نوشتن انگلیسی کیبورد روی فارسی مانده باشد، همین میانبر در جهت عکس هم کار می‌کند.

[معرفی تایپ‌فلیپ در سایت سجاد پروانه](https://sajadparvaneh.ir/typeflip/) · [راهنمای فارسی و انتخاب چیدمان](README.fa.md)

## Keyboard layout examples

| English keys | Intended text | Choose in TypeFlip |
| --- | --- | --- |
| `sghl` | سلام | Persian or Persian Standard |
| `lvpfh` | مرحبا | Arabic 101 |
| `ghbdtn` | привет | Russian |
| `i;ik` | ışık | Turkish Q |
| `kduof,f` | merhaba | Turkish F |
| `ghbdsn` | привіт | Ukrainian |
| `geia` | γεια | Greek |
| `akuo` | שלום | Hebrew |

For reverse Turkish F conversion of ASCII-only words, choose **To English**. For mixed selections use explicit directions. These tables cover printable US key positions and Shift. Dead-key composition, AltGr and extra ISO keys are outside the mapping. Choose the layout that matches your keyboard. For example, the Persian letter **پ** is on the backslash key in Persian and on **M** in Persian Standard.

## Start here

1. Download the portable EXE on Windows 10 or 11 x64. Exit any older copy from the tray first. The binary is unsigned. Check the SHA-256 against the release before running.
2. Choose **Persian**, **Persian Standard**, **Arabic 101**, **Russian**, **Turkish Q/F**, **Ukrainian**, **Greek** or **Hebrew**. Each pairs with English. Try the preview to confirm your layout. The interface follows Windows, falling back to English. Override it in Settings → Language (English, Persian, Arabic, Turkish, Russian).
3. Select editable text, press the shortcut and stay in the same field until the result appears. Use Ctrl + Z immediately in the destination editor to undo if supported.

The shortcut can be changed from the drop-down. Closing the window hides it in the tray. Pause, exit or enable hidden startup from the app.

## Conversion modes

- **Smart** skips common words, numbers and patterns such as links, email addresses and backtick-delimited code. Heuristics can miss valid words.
- **Full** infers the direction per whitespace-delimited token without smart exclusions.
- **From English / To English** force a direction. Turn off accidental capital correction when reproducing Shift combinations.

## Compatibility and limits

The earlier v1.2.1 EXE was tested with a short selection in a Word document, the Excel formula bar while editing A1, a local Chrome textarea and Telegram Desktop search. Both directions worked for the Persian example. The 1.3.0 release was checked with automated layout tests, isolated Windows controls and a packaged UI smoke test. Whole worksheets, protected documents, mixed formatting and chat message composition were outside those checks.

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

The build uses TypeFlip.spec and creates dist/TypeFlip-1.3.0.exe. The installer script in dist is optional and expects the EXE beside it. The experimental Firefox popup in extension has a separate version and fewer conversion rules. Run the desktop app from source with python main.py.

## Project

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Sajad Parvaneh AI Studio](https://sajadparvaneh.ir/typeflip/)

Copyright 2026 Sajad Parvaneh AI Studio. TypeFlip is licensed under [GPL-3.0-only](LICENSE). See [third-party components](THIRD_PARTY.md).
