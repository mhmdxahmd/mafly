# Shizuku-Mafly 13.7.0

A Mafly-branded build of Shizuku 13.7.0 (Apache License 2.0), fixing the **guaranteed crash of Shizuku 13.6.0 on Android 17**.

- Version name: `13.7.0-mafly`
- Version code: `130701` (higher than the previous `130700`, upgrades in place)
- Package: `moe.shizuku.privileged.api` (same as upstream, so uninstall the official app first)

---

## Why it crashed on Android 17

Android 17 (SDK 37) raised the permission required to write system settings such as `adb_wifi_enabled` and `adb_enabled`; those writes now need `MANAGE_DEBUGGING`. Version 13.6.0 only holds `WRITE_SECURE_SETTINGS`, so the write throws `SecurityException`, nothing catches it, and the whole process dies. That is the “tap start, app closes” symptom.

It was not a pairing mistake on your side — 13.6.0 simply was not adapted to Android 17.

---

## What changed

### 1. Crash fixes (two places)

| Where | Problem | Fix |
|---|---|---|
| `AdbDialogFragment` | Writing global settings while showing the wireless-debugging dialog threw, killing the app | Wrapped in try-catch; on failure it logs and continues instead of crashing |
| `BootCompleteReceiver` | Same write on boot killed the receiver | Wrapped in try-catch, and the mDNS probe now **retries 4 times** (8 s each) so a slow Wi-Fi association after boot no longer gives up immediately |

Result: **the UI no longer crashes even when the write is denied**. Wireless debugging still has to be enabled by you in Developer options (Android 17 forbids apps from doing it) — see “Install”.

### 2. Mafly branding

- App name: `Shizuku-Mafly`
- Icon: your logo, generated for every density (48/72/96/144/192 px) + adaptive icon (108dp foreground/background) + Android TV banner
- New “Mafly” section in Settings, each item opens directly:
  - GitHub repository → https://github.com/mhmdxahmd/mafly
  - Telegram channel → https://t.me/flymaf
  - Telegram group → https://t.me/+vBTBjfJsag4xYmRk
  - Website → https://maflya.com/
  - Email → x@maflya.com
- About dialog: source link points to your repository, plus a line with GitHub / Telegram / website / email

### 3. Languages

- Switch inside the app: **Settings → Language**
  - 中文 (Simplified Chinese)
  - English
  - العربية (Arabic, RTL supported)
  - فارسی (Persian, RTL supported)
  - plus all other languages Shizuku already ships
- All strings added in this build (the five Mafly links, the About line) are translated into **Chinese / English / Arabic / Persian**; other languages fall back to English.

---

## Install (phone only)

1. **Uninstall the official Shizuku first.** The signature differs; without uninstalling you get “App not installed”. Existing grants are cleared and must be re-granted once.
2. Install `Shizuku-Mafly-13.7.0.apk`, allow installing unknown apps.
3. Open **Developer options → Wireless debugging** and enable it manually (Android 17 does not let the app do it).
4. Open Shizuku-Mafly → “Start via wireless debugging” → “Pair”.
5. In the system wireless debugging screen tap “Pair device with pairing code” and type the 6-digit code into the app.
6. Go back and tap “Start”. When the service shows as running, you are done.
7. Re-grant Shizuku access in the apps that need it.

> **After a reboot**: wireless debugging turns itself off. Enable it again and tap Start once more. This is an Android 17 restriction, not a bug in this build.

---

## Known limits

- Start on boot: now fails safely and retries 4 times, but it still requires wireless debugging to be on after a reboot.
- If your case is **crash on opening the app** (not on tapping Start), there is another `UserService` NPE in the startup chain. That one needs root (KernelSU / Magisk) or an upstream fix.
- This APK builds and passes signature verification, and both patches are in the code. “It really does not crash on your phone” still needs one real run on your device.

---

## Build it yourself (for publishing on GitHub)

Requirements:

- JDK **21**
- Android SDK **Platform 36** + **Build-Tools 36.0.0**
- NDK **29.0.13113456**
- CMake **3.31.0**

```bash
./gradlew assembleRelease
```

Output: `manager/build/outputs/apk/release/`

Signing: create `signing.properties` in the project root:

```properties
KEYSTORE_FILE=../your.jks
KEYSTORE_PASSWORD=yourpassword
KEYSTORE_ALIAS=youralias
KEYSTORE_ALIAS_PASSWORD=yourpassword
```

Without that file the build falls back to the debug signature — installable, but it cannot upgrade the official app.

Where to change things (all under `manager/`):

| What | File |
|---|---|
| App name | `src/main/res/values/strings.xml` (`app_name`) |
| Icon | `src/main/res/mipmap-*/ic_launcher*.png`, `drawable-v26/ic_launcher.xml` |
| Links | `src/main/java/moe/shizuku/manager/MaflyLinks.kt` |
| Settings entries | `src/main/res/xml/settings.xml` + `settings/SettingsFragment.kt` |
| About dialog | `src/main/res/layout/about_dialog.xml` + `home/HomeActivity.kt` |
| Version | root `build.gradle` (`versionCode` / `versionName`) |

---

## Publishing notes

- The source is **Apache License 2.0**: redistribute and modify freely, just keep `LICENSE`.
- Add a `NOTICE` describing your changes (one is included in this repository).
- Never commit your keystore or its passwords.
- APKs signed with different keys cannot be installed over each other.

---

## Links

- GitHub: https://github.com/mhmdxahmd/mafly
- Telegram channel: https://t.me/flymaf
- Telegram group: https://t.me/+vBTBjfJsag4xYmRk
- Website: https://maflya.com/
- Email: x@maflya.com

Upstream: Shizuku by RikkaApps — https://github.com/RikkaApps/Shizuku
