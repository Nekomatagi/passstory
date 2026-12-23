# PassStory

A small Windows app that makes a strong passphrase you can remember: 24 short words, told as four silly stories.

- One file, `PassStory.exe`. No install.
- Works offline. Your words are never saved or sent anywhere.
- Every word has 6 letters or fewer, picked with the system's secure random generator.
- 24 words = 112 bits. 18 words = 84 bits.
- Copied words stay out of Win+V history and are cleared after 60 seconds or when you close the app.

Needs Windows 10 or 11 with Microsoft Edge WebView2, which is normally already there.

## Get the exe

Open **Releases** and download `PassStory.exe`. To make a new release, change the version in `src-tauri/Cargo.toml` and `src-tauri/tauri.conf.json`, then push a tag such as `v0.1.1`.

## Files

| Path | What it is |
|---|---|
| `ui/index.html` | The whole screen: look, words and buttons |
| `src-tauri/src/main.rs` | The app window and the clipboard |
| `test/ui_test.py` | Button checklist |
| `test/exe_test.py` | Test of the real exe on Windows |

© 2026 Nekomatagi. All rights reserved.
