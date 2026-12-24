# PassStory

A small Windows app that makes a strong passphrase you can remember: 24 short words, told as four silly stories.

- One file, `PassStory.exe`. No install.
- Works offline. Your words are never saved or sent anywhere.
- Every word has 6 letters or fewer, picked with the system's secure random generator.
- 24 words = 112 bits. 18 words = 84 bits.
- Copied words stay out of Win+V history and are cleared after 60 seconds or when you close the app.

Needs Windows 10 or 11 with Microsoft Edge WebView2, which is normally already there.

## Get the exe

Open **Releases** and download `PassStory.exe`. The app is not signed yet, so Windows shows "unknown publisher". To check your download, run this in PowerShell and compare the result with `SHA256.txt` in the same release:

```powershell
Get-FileHash .\PassStory.exe
```

## Use it for an SSH key

The app gives you the right command. It adds a passphrase to a key you already have:

```powershell
ssh-keygen -p -f "$HOME\.ssh\id_ed25519"
```

## Make a new release

Change the version in `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock` and `src-tauri/tauri.conf.json`, then push a tag such as `v0.1.2`. GitHub builds the exe, tests it on Windows and publishes it.

## Files

| Path | What it is |
|---|---|
| `ui/index.html` | The whole screen: look, words and buttons |
| `src-tauri/src/main.rs` | The app window and the clipboard |
| `test/ui_test.py` | Button checklist |
| `test/exe_test.py` | Test of the real exe on Windows |

MIT licence, © 2026 Nekomatagi. The parts made by others are listed in `THIRD-PARTY-NOTICES.txt`.
