# Shizuku 13.7.0 — Android 17 crash fix

### The symptom

- On Android 17, Shizuku 13.6.0 dies the moment you tap "Start via wireless debugging" — the dialog appears and the app vanishes.
- Reopening does not help; the service never comes up.
- Same after a reboot: the boot receiver crashes too, with a `SecurityException` in logcat.

### Root cause: one unnecessary settings write, not the service

While showing the wireless-debugging dialog, 13.6.0 writes three global settings values to pre-enable wireless debugging for you:

```java
Settings.Global.putInt(cr, "adb_wifi_enabled", 1);
Settings.Global.putInt(cr, Settings.Global.ADB_ENABLED, 1);
Settings.Global.putLong(cr, "adb_allowed_connection_time", 0L);
```

Android 17 (SDK 37) raised the bar for exactly this path: these writes moved from `WRITE_SECURE_SETTINGS` to `MANAGE_DEBUGGING`. Shizuku only holds the former (a normal app cannot even request the latter), so the three lines throw `SecurityException`.

The code had no try-catch. The exception is thrown inside the dialog button callback, nothing catches it, the process is killed — which the user sees as "tap and it closes".

So the crash is not in starting the service. It happens in an optional convenience write right before it. The service, the ADB connection and the authorisation flow are all fine; they were simply never reached.

### Fix 1 — guard the write in `AdbDialogFragment`

Wrap the three writes in try-catch, log and continue on failure:

```kotlin
// Android 17 (SDK 37): mutating these global settings now requires MANAGE_DEBUGGING.
// With only WRITE_SECURE_SETTINGS the write throws SecurityException, which used to
// kill the whole app. Never let this optional convenience crash the manager.
try {
    Settings.Global.putInt(cr, "adb_wifi_enabled", 1)
    Settings.Global.putInt(cr, Settings.Global.ADB_ENABLED, 1)
    Settings.Global.putLong(cr, "adb_allowed_connection_time", 0L)
} catch (tr: Throwable) {
    Log.w(LOG_TAG, "failed to enable wireless debugging by writing global settings", tr)
}
```

Result: if the write is denied, that step is skipped and the dialog, pairing and start flow continue normally. You enable the toggle yourself under **Developer options → Wireless debugging** — Android 17 requires that anyway.

### Fix 2 — same guard in `BootCompleteReceiver`, plus retries

Start-on-boot (`adbStart()`) uses the same writes and killed the receiver as well, so it gets the same try-catch.

The post-boot mDNS probe now retries: "scan for 3 seconds, give up" became **up to 4 rounds, 8 seconds each** (`repeat(4) { … latch.await(8, TimeUnit.SECONDS) }`). Wi-Fi association, DHCP and the adbd mDNS advertisement regularly take longer than 3 seconds after boot; giving up after one attempt is one of the reasons the service never started by itself after a reboot.

`goAsync()` and `finally { pending.finish() }` are kept, so the receiver is not reclaimed early.

### Scope of changes

Only two files:

- `manager/src/main/java/moe/shizuku/manager/home/AdbDialogFragment.kt`
- `manager/src/main/java/moe/shizuku/manager/receiver/BootCompleteReceiver.kt`

Core service logic, the `api` / `server` / `starter` / `shell` modules, AIDL interfaces, permission declarations, the package name and the authorisation flow are identical to upstream 13.7.0 — not a byte touched.

### Side by side

| | Official 13.6.0 | This build 13.7.0 |
|---|---|---|
| Android 17, tap Start | **crash** | **no crash**, failed write is only logged |
| Where it died | uncaught `SecurityException` | caught by try-catch |
| Start on boot | receiver crashes | no crash, 4 × 8 s retries |
| Service / ADB / auth logic | as shipped | identical to upstream 13.7.0 |

### Install

1. **Uninstall the official Shizuku first.** The signature differs; otherwise you get "App not installed". Uninstalling clears existing grants — you will have to authorise once more.
2. Install this build's APK, allow installing unknown apps.
3. Open **Developer options → Wireless debugging** and enable it manually (Android 17 does not let the app do it — that is exactly the step that crashed upstream).
4. Open the app → "Start via wireless debugging" → "Pair".
5. On the system wireless-debugging screen tap "Pair device with pairing code" and type the 6-digit code into the app.
6. Go back and tap "Start". When the service shows as running, you are done.
7. Re-grant Shizuku access in the apps that need it.

> **After a reboot**: wireless debugging turns itself off. Enable it again and tap Start. That is an Android 17 restriction, not a bug in this build.

### Build it yourself

Requirements:

- JDK **21**
- Android SDK **Platform 36** + **Build-Tools 36.0.0**
- NDK **29.0.13113456**
- CMake **3.31.0**

```bash
git clone --recursive https://github.com/mhmdxahmd/mafly.git
cd mafly
./gradlew assembleRelease
```

> Do not drop `--recursive`: `api` is a submodule and the build fails without it.

Output: `manager/build/outputs/apk/release/`

Signing — create `signing.properties` in the project root:

```properties
KEYSTORE_FILE=../your.jks
KEYSTORE_PASSWORD=yourpassword
KEYSTORE_ALIAS=youralias
KEYSTORE_ALIAS_PASSWORD=yourpassword
```

Without that file the build falls back to the debug signature — installable, but it cannot update over the official app.

### Known limits

- **Start on boot**: no longer crashes and retries 4 times, but only if wireless debugging is still enabled at boot (Android 17 turns it off on reboot).
- **Crash immediately on app launch** (not on tapping Start): that is a separate null pointer in `UserService`. Only root (KernelSU / Magisk) can work around it; this build leaves that part alone.
- The package compiles, signature verification passes and both patches are present in the dex — but "does it really not crash on your device" still needs one run on your phone.

### Licence

Source is under the **Apache License 2.0**: free to distribute and modify, keep `LICENSE` and `NOTICE`. Do not commit keystores or passwords; APKs signed with different keys cannot update over each other.

Upstream: Shizuku by RikkaApps — https://github.com/RikkaApps/Shizuku
