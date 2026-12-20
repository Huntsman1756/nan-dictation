# NaN Dictation

[![Windows build](https://github.com/Huntsman1756/nan-dictation/actions/workflows/windows.yml/badge.svg)](https://github.com/Huntsman1756/nan-dictation/actions/workflows/windows.yml)
[![Built with NaN](https://nan.builders/badge/built-with-nan-compact.svg)](https://nan.builders/?ref=built-with-nan)

Press **F8**, speak, then press **F8** again. NaN Dictation sends your recording to [NaN Whisper](https://nan.builders/docs/models) and copies the transcript to the Windows clipboard. Review the text before pasting it into a terminal or AI assistant. The app never presses Enter or runs commands.

Independent Windows x64 client. Requires internet access and your own NaN API key. Check your plan for usage limits and costs.

## Get started

1. Download the installer or portable executable from [Releases](https://github.com/Huntsman1756/nan-dictation/releases). The builds are unsigned. Verify the SHA-256 checksum before running.
2. Open **Edit environment variables for your account** in Windows. Add a user variable named `NAN_BUILDERS_API_KEY` with your own key. Keep it private. Environment variables are readable by processes running as your user.
3. Launch **NaN Dictation**. Allow microphone access for desktop apps. Windows uses your default input device.
4. Press **F8** to start. Press it again to send, or click **Discard** to cancel. Recording stops and uploads automatically after ten minutes.
5. Paste with **Ctrl+V** or **Ctrl+Shift+V**. If the clipboard is busy, click **Copy**. If the request fails, use **Retry** before starting another recording.

Minimize to keep the shortcut active. Use the tray icon to restore or exit. Closing the window exits the app. If the shortcut is taken, use the on-screen buttons or change the key.

## Settings

Change these user environment variables and relaunch the app.

| Variable | Default | Purpose |
| --- | --- | --- |
| `NAN_BUILDERS_API_KEY` | Required | API credential. Falls back to `NAN_API_KEY`. |
| `DICTATION_HOTKEY` | `F8` | Global shortcut from F1 through F11. |
| `DICTATION_LANGUAGE` | `es` | Spoken language code. Use `en` for English. |

## Privacy

The app holds recorded audio in memory and sends it to `https://api.nan.builders/v1/audio/transcriptions` over HTTPS. Failed uploads remain available in memory for retry until the next recording or exit. The app writes no recording files or transcript logs. Windows clipboard history, sync and other apps may retain copied text. Review the provider's data policies before dictating sensitive material.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) to run from source, test or build. Report vulnerabilities through [private reporting](SECURITY.md).

Released under the [MIT license](LICENSE).
