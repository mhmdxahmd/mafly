# Shizuku-Mafly 13.7.0

**中文** · [English](#english) · [العربية](#العربية) · [فارسی](#فارسی)

[![Android](https://img.shields.io/badge/Android-7.0%2B-green.svg)](https://developer.android.com)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Build](https://img.shields.io/badge/Build-passing-brightgreen.svg)](#)
[![Based on](https://img.shields.io/badge/Based%20on-Shizuku%2013.7.0-informational.svg)](https://github.com/RikkaApps/Shizuku)

> A Mafly-branded build of Shizuku 13.7.0 (Apache 2.0), fixing the guaranteed crash of Shizuku 13.6.0 on Android 17.
> Click a language above to jump to its section.

---

## 中文

[**中文**](#中文) · [English](#english) · [العربية](#العربية) · [فارسی](#فارسی)

基于 Shizuku 13.7.0 上游开源代码（Apache License 2.0）构建的 Mafly 品牌版，修掉了 **Shizuku 13.6.0 在 Android 17 上必崩** 的问题。

| 项目 | 值 |
|---|---|
| 应用名 | Shizuku-Mafly |
| 版本名 | `13.7.0-mafly` |
| 版本号 | `130701` |
| 包名 | `moe.shizuku.privileged.api`（与官方一致，必须先卸载官方版） |
| 源码基线 | Shizuku 13.7.0（RikkaApps，Apache 2.0） |
| 修复目标 | 13.6.0 在 Android 17 / SDK 37 上「点启动就闪退」 |

### 相对原版，到底改了什么

一共 **6 处** 改动，其余代码与上游 13.7.0 完全一致。

#### ① 崩溃修复：`AdbDialogFragment`

原版在弹出「通过无线调试启动」对话框时，直接往系统设置里写 `adb_wifi_enabled`、`adb_enabled`、`adb_allowed_connection_time`。

Android 17（SDK 37）把这类写入的权限抬到了 `MANAGE_DEBUGGING`，而 App 只有 `WRITE_SECURE_SETTINGS`。写进去就抛 `SecurityException`，异常没人接 → 整个进程死 → 你看到的「闪退」。

本版：把三行写入包进 try-catch，写不进去就记日志跳过，**界面不再崩**。这只是「替用户顺手打开无线调试」的便利功能，失败不影响手动开启。

#### ② 崩溃修复：`BootCompleteReceiver`

开机自启走同一条写入路径，同样会把接收器崩掉。

本版：同样的 try-catch；另外把开机后的 mDNS 探测从「等 3 秒扫一次，扫不到就放弃」改成 **最多重试 4 次，每次等 8 秒**。开机后 Wi-Fi 关联慢、DHCP 还没拿到地址的情况，不再一次失败就放弃。

#### ③ Mafly 品牌

- 应用名：`Shizuku` → **`Shizuku-Mafly`**
- 图标：换成你的 LOGO，生成了 48/72/96/144/192 px 五档 + 自适应图标（108dp 前景/背景）+ Android TV banner
- 启动器里图标和名字都跟官方版区分开，装一起也不会认错

#### ④ 设置页新增「Mafly」区域

原版设置里没有这个区域。现在页面上多了一组，点一下直接跳转：

| 条目 | 地址 |
|---|---|
| GitHub 仓库 | https://github.com/mhmdxahmd/mafly |
| Telegram 频道 | https://t.me/flymaf |
| Telegram 群组 | https://t.me/+vBTBjfJsag4xYmRk |
| 官方网站 | https://maflya.com/ |
| 联系邮箱 | x@maflya.com |

链接全部集中在 `MaflyLinks.kt` 一个文件里，以后要换地址只改这一处。

#### ⑤ 关于对话框

「关于」里源码链接从上游 `RikkaApps/Shizuku` 改成你的仓库地址，并多出一行 GitHub / Telegram / 官网 / 邮箱。

#### ⑥ 构建与版本号

- `versionCode` / `versionName` 写死成 `130701` / `13.7.0-mafly`，不再用 git 提交数计算 —— 下载 zip 解压后没有 `.git` 也能正常编译
- 子模块地址从 `git@github.com:...`（SSH）改成 `https://github.com/...`，没有配 SSH key 的人也能拉源码

#### 语言（不算改动，是上游自带 + 我们补翻译）

应用内切换路径：**设置 → 语言**，可选 中文（简体）/ English / العربية / فارسی / 跟随系统，以及 Shizuku 原有的其它语言。

本次新增的文字（Mafly 那五项、关于页链接、说明）都翻了四种语言：中文、英文、阿拉伯文、波斯文，阿语和波斯语的 RTL 从右到左排版正常。其它语言回退到英文。

#### 没动的东西（放心）

核心服务逻辑、`api` / `server` / `starter` / `shell` 模块、AIDL 接口、权限声明、包名、授权流程 —— 全部与上游 13.7.0 一致。所以它跟官方版行为一样，只是不崩、带了你的品牌。

### 一眼看懂的对比表

| | 官方 13.6.0 | 上游 13.7.0 | 本版 13.7.0-mafly |
|---|---|---|---|
| Android 17 点启动 | **闪退** | 上游代码 | **不崩**（写入失败只记日志） |
| 开机自启 | 崩接收器，3 秒扫一次 | 上游代码 | 不崩，重试 4 次 × 8 秒 |
| 应用名 / 图标 | Shizuku / 官方图标 | 同左 | **Shizuku-Mafly / 你的 LOGO** |
| 设置页品牌入口 | 无 | 无 | **5 项（GitHub/TG/群/官网/邮箱）** |
| 关于页源码链接 | 上游仓库 | 上游仓库 | **你的仓库 + 联系信息** |
| 包名 | `moe.shizuku.privileged.api` | 同左 | 同左（需先卸官方） |
| 版本号 | 1086 | 上游 | **130701** |
| 免 git 编译 | — | 需要 git 信息 | **解压即编** |

### 安装（只用手机）

1. **先卸载官方 Shizuku**。签名不同，不卸载会提示「应用未安装」。卸载后原来的授权会清掉，需要重新授权一次。
2. 安装 `Shizuku-Mafly-13.7.0.apk`，允许「安装未知应用」。
3. 打开手机 **开发者选项 → 无线调试**，手动打开（Android 17 不允许 App 替你开，这正是原版崩掉的那一步）。
4. 打开 Shizuku-Mafly → 点「通过无线调试启动」→ 点「配对」。
5. 系统无线调试页面点「使用配对码配对设备」，把 6 位配对码填进 App。
6. 返回 App 点「启动」，状态显示服务在跑就成了。
7. 回到需要用 Shizuku 的 App 里重新授权。

> **重启手机后**：无线调试会自动关闭，重新打开一次再点「启动」。这是 Android 17 的限制，不是这一版的问题。

### 自己编译（放 GitHub 给别人打包）

环境要求：

- JDK **21**
- Android SDK **Platform 36** + **Build-Tools 36.0.0**
- NDK **29.0.13113456**
- CMake **3.31.0**

```bash
git clone --recursive https://github.com/mhmdxahmd/mafly.git
cd mafly
./gradlew assembleRelease
```

> 注意 `--recursive`，`api` 是子模块，不拉子模块编不过。

产物：`manager/build/outputs/apk/release/`

签名：项目根目录放 `signing.properties`

```properties
KEYSTORE_FILE=../your.jks
KEYSTORE_PASSWORD=你的密码
KEYSTORE_ALIAS=你的别名
KEYSTORE_ALIAS_PASSWORD=你的密码
```

没有这个文件时自动退回 debug 签名 —— 也能装，但没法覆盖官方版。

要改的地方（都在 `manager/`）：

| 内容 | 文件 |
|---|---|
| 应用名 | `src/main/res/values/strings.xml`（`app_name`） |
| 图标 | `src/main/res/mipmap-*/ic_launcher*.png`、`drawable-v26/ic_launcher.xml` |
| 链接 | `src/main/java/moe/shizuku/manager/MaflyLinks.kt` |
| 设置页条目 | `src/main/res/xml/settings.xml` + `settings/SettingsFragment.kt` |
| 关于页 | `src/main/res/layout/about_dialog.xml` + `home/HomeActivity.kt` |
| 版本号 | 根 `build.gradle`（`versionCode` / `versionName`） |

### 已知限制

- **开机自启**：已改成失败不崩 + 重试 4 次，但前提是你重启后无线调试是开着的。
- **一开 App 就闪退**（不是点启动才崩）：那是另一处 `UserService` 的 NPE，除了 root（KernelSU / Magisk）只能等上游修，本版没动那部分。
- 本包编译通过、签名校验通过、两处补丁都在 dex 里；但「装到你手机上真的不崩」需要你自己跑一遍才算数。

### 放 GitHub 的注意事项

- 源码是 **Apache License 2.0**：可以自由分发和修改，**保留 `LICENSE`** 即可。
- 建议保留 `NOTICE` 说明你改了哪些（本仓库已附）。
- 不要把 keystore 和密码提交进仓库。
- 不同密钥签名的 APK **不能互相覆盖安装**。
- 发布 Release 时把 APK 传上去，别塞进 git 仓库（几十 MB，仓库会越来越臃肿）。

### 联系

- GitHub：https://github.com/mhmdxahmd/mafly
- Telegram 频道：https://t.me/flymaf
- Telegram 群组：https://t.me/+vBTBjfJsag4xYmRk
- 网站：https://maflya.com/
- 邮箱：x@maflya.com

原项目：Shizuku by RikkaApps — https://github.com/RikkaApps/Shizuku

---

## English

[中文](#中文) · [**English**](#english) · [العربية](#العربية) · [فارسی](#فارسی)

A Mafly-branded build of Shizuku 13.7.0 (Apache License 2.0), fixing the **guaranteed crash of Shizuku 13.6.0 on Android 17**.

| Item | Value |
|---|---|
| App name | Shizuku-Mafly |
| Version name | `13.7.0-mafly` |
| Version code | `130701` |
| Package | `moe.shizuku.privileged.api` (same as upstream — uninstall the official app first) |
| Source base | Shizuku 13.7.0 by RikkaApps, Apache 2.0 |
| Fixes | 13.6.0 crashing on Android 17 / SDK 37 whenever wireless debugging was started |

### What is different from the original

Six changes in total. Everything else is upstream 13.7.0, untouched.

#### 1. Crash fix — `AdbDialogFragment`

Upstream writes `adb_wifi_enabled`, `adb_enabled` and `adb_allowed_connection_time` into global settings while showing the wireless-debugging dialog.

Android 17 (SDK 37) moved these writes behind `MANAGE_DEBUGGING`. The app only holds `WRITE_SECURE_SETTINGS`, so the write throws `SecurityException`, nothing catches it, and the process dies — the “tap start and it closes” symptom.

This build wraps the three writes in try-catch: on failure it logs and moves on, **the UI no longer crashes**. It was only a convenience that pre-enabled wireless debugging; failing it does not prevent you from enabling it manually.

#### 2. Crash fix — `BootCompleteReceiver`

Start-on-boot used the same write path and killed the receiver as well.

This build: same try-catch, plus the post-boot mDNS probe now **retries up to 4 times, 8 seconds each**, instead of scanning once for 3 seconds and giving up. A slow Wi-Fi association or a late DHCP lease no longer means an immediate failure.

#### 3. Mafly branding

- App name: `Shizuku` → **`Shizuku-Mafly`**
- Icon replaced with your logo: 48/72/96/144/192 px densities, adaptive icon (108dp foreground/background) and an Android TV banner
- Clearly distinguishable from the official app in the launcher

#### 4. New “Mafly” section in Settings

Not present upstream. Each item opens directly:

| Entry | URL |
|---|---|
| GitHub repository | https://github.com/mhmdxahmd/mafly |
| Telegram channel | https://t.me/flymaf |
| Telegram group | https://t.me/+vBTBjfJsag4xYmRk |
| Website | https://maflya.com/ |
| Email | x@maflya.com |

All URLs live in one file, `MaflyLinks.kt`, so re-branding later is a one-file edit.

#### 5. About dialog

The source link points to your repository instead of `RikkaApps/Shizuku`, plus an extra line with GitHub / Telegram / website / email.

#### 6. Build and version

- `versionCode` / `versionName` are pinned to `130701` / `13.7.0-mafly` instead of being computed from git commit counts — a plain source zip without `.git` now builds fine
- Submodule URL switched from `git@github.com:...` (SSH) to `https://github.com/...`, so contributors without SSH keys can fetch it

#### Languages

In-app path: **Settings → Language** — 中文 (Simplified Chinese), English, العربية, فارسی, Follow system, plus every other language Shizuku ships.

All strings added by this fork (the five Mafly entries, the About line, the docs) are translated into Chinese, English, Arabic and Persian. Arabic and Persian render RTL correctly. Other languages fall back to English.

#### What was NOT touched

Core service logic, the `api` / `server` / `starter` / `shell` modules, AIDL interfaces, permission declarations, package name and the authorisation flow are identical to upstream 13.7.0. It behaves exactly like the official build — it just does not crash, and carries your brand.

### Side-by-side

| | Official 13.6.0 | Upstream 13.7.0 | This build 13.7.0-mafly |
|---|---|---|---|
| Android 17, tap Start | **crash** | upstream code | **no crash** (failed write is logged only) |
| Start on boot | receiver crashes, one 3 s scan | upstream code | no crash, 4 retries × 8 s |
| Name / icon | Shizuku / official | same | **Shizuku-Mafly / your logo** |
| Brand links in Settings | none | none | **5 entries (GitHub / TG / group / site / mail)** |
| Source link in About | upstream | upstream | **your repository + contact** |
| Package | `moe.shizuku.privileged.api` | same | same (uninstall official first) |
| Version code | 1086 | upstream | **130701** |
| Build without git | — | needs git info | **unzip and build** |

### Install (phone only)

1. **Uninstall the official Shizuku first.** The signature differs; without uninstalling you get “App not installed”. Existing grants are cleared and must be re-granted once.
2. Install `Shizuku-Mafly-13.7.0.apk`, allow installing unknown apps.
3. Open **Developer options → Wireless debugging** and enable it manually (Android 17 does not let the app do it — that is exactly the step that crashed upstream).
4. Open Shizuku-Mafly → “Start via wireless debugging” → “Pair”.
5. In the system wireless debugging screen tap “Pair device with pairing code” and type the 6-digit code into the app.
6. Go back and tap “Start”. When the service shows as running, you are done.
7. Re-grant Shizuku access in the apps that need it.

> **After a reboot**: wireless debugging turns itself off. Enable it again and tap Start once more. This is an Android 17 restriction, not a bug in this build.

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

> `--recursive` matters: `api` is a submodule and the build fails without it.

Output: `manager/build/outputs/apk/release/`

Signing — create `signing.properties` in the project root:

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

### Known limits

- **Start on boot**: now fails safely and retries 4 times, but it still needs wireless debugging to be on after a reboot.
- **Crash on opening the app** (not on tapping Start): that is a different `UserService` NPE in the startup chain. It needs root (KernelSU / Magisk) or an upstream fix; this build does not touch it.
- The APK builds, passes signature verification and both patches are in the dex — but “it really does not crash on your phone” still needs one real run on your device.

### Publishing notes

- Source is **Apache License 2.0**: redistribute and modify freely, just keep `LICENSE`.
- Keep the `NOTICE` describing your changes (included).
- Never commit your keystore or its passwords.
- APKs signed with different keys **cannot** be installed over each other.
- Publish the APK as a Release asset, not inside the git tree.

### Links

- GitHub: https://github.com/mhmdxahmd/mafly
- Telegram channel: https://t.me/flymaf
- Telegram group: https://t.me/+vBTBjfJsag4xYmRk
- Website: https://maflya.com/
- Email: x@maflya.com

Upstream: Shizuku by RikkaApps — https://github.com/RikkaApps/Shizuku

---

## العربية

[中文](#中文) · [English](#english) · [**العربية**](#العربية) · [فارسی](#فارسی)

نسخة بعلامة Mafly مبنية من الشيفرة المصدرية لـ Shizuku 13.7.0 (رخصة Apache 2.0)، وتُصلح **الانهيار المؤكد في Shizuku 13.6.0 على أندرويد 17**.

| البند | القيمة |
|---|---|
| اسم التطبيق | Shizuku-Mafly |
| اسم الإصدار | `13.7.0-mafly` |
| رقم الإصدار | `130701` |
| اسم الحزمة | `moe.shizuku.privileged.api` (مطابق للنسخة الرسمية — أزل تثبيت النسخة الرسمية أولاً) |
| أساس الشيفرة | Shizuku 13.7.0 من RikkaApps، رخصة Apache 2.0 |
| الإصلاح | انهيار 13.6.0 على أندرويد 17 / SDK 37 عند بدء التصحيح اللاسلكي |

### ما الذي تغيّر عن النسخة الأصلية

ستة تغييرات فقط. كل ما عداها هو الشيفرة الأصلية 13.7.0 دون تغيير.

#### ١. إصلاح الانهيار — `AdbDialogFragment`

النسخة الأصلية تكتب `adb_wifi_enabled` و `adb_enabled` و `adb_allowed_connection_time` في إعدادات النظام عند عرض نافذة «البدء عبر التصحيح اللاسلكي».

رفع أندرويد 17 (SDK 37) هذه الكتابة إلى صلاحية `MANAGE_DEBUGGING`، والتطبيق يملك `WRITE_SECURE_SETTINGS` فقط. لذلك تُطلق الكتابة استثناء `SecurityException` لا يعالجه أحد، فيموت التطبيق بالكامل — وهذا سبب «أضغط زر البدء فيُغلق التطبيق».

هذه النسخة تضع الأسطر الثلاثة داخل try-catch: إذا فشلت الكتابة تُسجَّل ملاحظة ويتابع التطبيق، **والواجهة لا تنهار**. كانت مجرد تسهيل لتشغيل التصحيح اللاسلكي، وفشلها لا يمنعك من تشغيله يدوياً.

#### ٢. إصلاح الانهيار — `BootCompleteReceiver`

البدء عند الإقلاع يسلك نفس مسار الكتابة، وكان يُسقط المستقبِل أيضاً.

هذه النسخة: نفس try-catch، بالإضافة إلى أن فحص mDNS بعد الإقلاع أصبح **يعيد المحاولة 4 مرات، 8 ثوانٍ لكل محاولة**، بدل مسح واحد لثلاث ثوانٍ ثم الاستسلام. تأخّر اتصال Wi-Fi أو تأخّر الحصول على عنوان DHCP لم يعد يعني فشلاً فورياً.

#### ٣. علامة Mafly

- اسم التطبيق: `Shizuku` ← **`Shizuku-Mafly`**
- الأيقونة: شعارك، مُولَّد لجميع الكثافات (48/72/96/144/192 بكسل) + أيقونة تكيّفية (108dp) + لافتة Android TV
- يظهر في قائمة التطبيقات باسم وأيقونة مختلفين تماماً عن النسخة الرسمية

#### ٤. قسم جديد «Mafly» في الإعدادات

غير موجود في النسخة الأصلية. كل عنصر يفتح مباشرة:

| العنصر | الرابط |
|---|---|
| مستودع GitHub | https://github.com/mhmdxahmd/mafly |
| قناة تيليجرام | https://t.me/flymaf |
| مجموعة تيليجرام | https://t.me/+vBTBjfJsag4xYmRk |
| الموقع الرسمي | https://maflya.com/ |
| البريد الإلكتروني | x@maflya.com |

كل الروابط في ملف واحد `MaflyLinks.kt`، فتبديلها لاحقاً تعديل ملف واحد فقط.

#### ٥. نافذة «حول»

رابط الشيفرة يشير إلى مستودعك بدل `RikkaApps/Shizuku`، مع سطر إضافي فيه GitHub وتيليجرام والموقع والبريد.

#### ٦. البناء والإصدار

- `versionCode` / `versionName` مثبّتان على `130701` / `13.7.0-mafly` بدل حسابهما من عدد التزامات git — أرشيف مصدري بدون `.git` يُبنى الآن بشكل طبيعي
- رابط الوحدة الفرعية تغيّر من `git@github.com:...` (SSH) إلى `https://github.com/...`، ليتمكن من لا يملك مفاتيح SSH من سحب الشيفرة

#### اللغات

المسار داخل التطبيق: **الإعدادات ← اللغة** — 中文 (الصينية المبسطة)، English، العربية، فارسی، اتباع النظام، وبقية اللغات التي تأتي مع Shizuku.

جميع النصوص المضافة في هذه النسخة (عناصر Mafly الخمسة، سطر «حول»، والملفات) مترجمة إلى الصينية والإنجليزية والعربية والفارسية، مع عرض صحيح للاتجاه من اليمين إلى اليسار. اللغات الأخرى تعود إلى الإنجليزية.

#### ما لم يُلمس

منطق الخدمة الأساسي، ووحدات `api` / `server` / `starter` / `shell`، وواجهات AIDL، وتصاريح الصلاحيات، واسم الحزمة، ومسار التفويض — كلها مطابقة للنسخة الأصلية 13.7.0. أي أنها تتصرّف تماماً كالنسخة الرسمية، لكنها لا تنهار وتحمل علامتك.

### مقارنة سريعة

| | الرسمية 13.6.0 | الأصلية 13.7.0 | هذه النسخة 13.7.0-mafly |
|---|---|---|---|
| أندرويد 17، ضغط «بدء» | **انهيار** | شيفرة أصلية | **بلا انهيار** (تُسجَّل الكتابة الفاشلة فقط) |
| البدء عند الإقلاع | انهيار المستقبِل، مسح واحد ٣ ثوانٍ | شيفرة أصلية | بلا انهيار، ٤ محاولات × ٨ ثوانٍ |
| الاسم / الأيقونة | Shizuku / الأيقونة الرسمية | كما هو | **Shizuku-Mafly / شعارك** |
| روابط العلامة في الإعدادات | لا يوجد | لا يوجد | **٥ عناصر (GitHub/تيليجرام/المجموعة/الموقع/البريد)** |
| رابط المصدر في «حول» | المستودع الأصلي | المستودع الأصلي | **مستودعك + معلومات التواصل** |
| اسم الحزمة | `moe.shizuku.privileged.api` | كما هو | كما هو (أزل الرسمية أولاً) |
| رقم الإصدار | 1086 | الأصلي | **130701** |
| البناء بدون git | — | يحتاج معلومات git | **فك الضغط وابنِ** |

### التثبيت (بالهاتف فقط)

1. **أزل تثبيت Shizuku الرسمي أولاً.** التوقيع مختلف، وبدون الإزالة تظهر رسالة «لم يتم تثبيت التطبيق». ستُلغى التصاريح السابقة وتحتاج إلى منحها مرة أخرى.
2. ثبّت `Shizuku-Mafly-13.7.0.apk` واسمح بتثبيت التطبيقات من مصادر غير معروفة.
3. افتح **خيارات المطوّر ← التصحيح اللاسلكي** وشغّله يدوياً (أندرويد 17 لا يسمح للتطبيق بذلك — وهذه بالضبط هي الخطوة التي كانت تنهار).
4. افتح Shizuku-Mafly ← «البدء عبر التصحيح اللاسلكي» ← «الاقتران».
5. في شاشة التصحيح اللاسلكي للنظام اضغط «اقتران الجهاز برمز الاقتران»، وأدخل الرمز المكوّن من 6 أرقام في التطبيق.
6. ارجع واضغط «بدء». عندما تظهر الخدمة قيد التشغيل تكون قد انتهيت.
7. امنح صلاحية Shizuku من جديد للتطبيقات التي تحتاجها.

> **بعد إعادة تشغيل الهاتف**: يُغلق التصحيح اللاسلكي تلقائياً. شغّله مرة أخرى واضغط «بدء». هذا قيد في أندرويد 17 وليس خللاً في هذا الإصدار.

### البناء بنفسك

المتطلبات:

- JDK **21**
- Android SDK **Platform 36** + **Build-Tools 36.0.0**
- NDK **29.0.13113456**
- CMake **3.31.0**

```bash
git clone --recursive https://github.com/mhmdxahmd/mafly.git
cd mafly
./gradlew assembleRelease
```

> انتبه إلى `--recursive`: الوحدة `api` وحدة فرعية، وبدونها يفشل البناء.

الناتج: `manager/build/outputs/apk/release/`

التوقيع: ضع ملف `signing.properties` في جذر المشروع:

```properties
KEYSTORE_FILE=../your.jks
KEYSTORE_PASSWORD=كلمة_المرور
KEYSTORE_ALIAS=الاسم_المستعار
KEYSTORE_ALIAS_PASSWORD=كلمة_المرور
```

بدون هذا الملف يستخدم البناء توقيع debug — قابل للتثبيت، لكنه لا يستطيع التحديث فوق النسخة الرسمية.

أماكن التعديل (كلها داخل `manager/`):

| المحتوى | الملف |
|---|---|
| اسم التطبيق | `src/main/res/values/strings.xml` (`app_name`) |
| الأيقونة | `src/main/res/mipmap-*/ic_launcher*.png` و `drawable-v26/ic_launcher.xml` |
| الروابط | `src/main/java/moe/shizuku/manager/MaflyLinks.kt` |
| عناصر الإعدادات | `src/main/res/xml/settings.xml` + `settings/SettingsFragment.kt` |
| نافذة «حول» | `src/main/res/layout/about_dialog.xml` + `home/HomeActivity.kt` |
| الإصدار | `build.gradle` في الجذر (`versionCode` / `versionName`) |

### قيود معروفة

- **البدء عند الإقلاع**: أصبح يفشل بأمان ويعيد المحاولة 4 مرات، لكنه ما زال يحتاج التصحيح اللاسلكي مفتوحاً بعد إعادة التشغيل.
- **انهيار بمجرد فتح التطبيق** (لا عند الضغط على «بدء»): هذا استثناء `UserService` NPE آخر في سلسلة الإقلاع، وحله يحتاج root (KernelSU / Magisk) أو إصلاحاً من المشروع الأصلي؛ هذه النسخة لا تمسّه.
- الحزمة تُبنى بنجاح وتجتاز التحقق من التوقيع والإصلاحان في الشيفرة — لكن التأكد من «عدم الانهيار على هاتفك فعلاً» يحتاج تجربة واحدة على جهازك.

### ملاحظات النشر

- الشيفرة تحت **Apache License 2.0**: التوزيع والتعديل بحرية، فقط احتفظ بملف `LICENSE`.
- احتفظ بملف `NOTICE` الذي يوضح تغييراتك (مرفق).
- لا ترفع ملف الـ keystore أو كلمات مروره إلى المستودع.
- الحزم الموقّعة بمفاتيح مختلفة **لا** يمكن تثبيتها فوق بعضها.
- انشر ملف APK كمرفق Release وليس داخل شجرة git.

### روابط

- GitHub: https://github.com/mhmdxahmd/mafly
- قناة تيليجرام: https://t.me/flymaf
- مجموعة تيليجرام: https://t.me/+vBTBjfJsag4xYmRk
- الموقع: https://maflya.com/
- البريد: x@maflya.com

المشروع الأصلي: Shizuku by RikkaApps — https://github.com/RikkaApps/Shizuku

---

## فارسی

[中文](#中文) · [English](#english) · [العربية](#العربية) · [**فارسی**](#فارسی)

نسخه‌ای با برند Mafly، ساخته‌شده از کد منبع Shizuku 13.7.0 (مجوز Apache 2.0)، که **کرش قطعی Shizuku 13.6.0 روی اندروید 17** را برطرف می‌کند.

| مورد | مقدار |
|---|---|
| نام برنامه | Shizuku-Mafly |
| نام نسخه | `13.7.0-mafly` |
| شماره نسخه | `130701` |
| نام بسته | `moe.shizuku.privileged.api` (همان نسخه اصلی — ابتدا نسخه رسمی را حذف کنید) |
| پایه کد | Shizuku 13.7.0 از RikkaApps، مجوز Apache 2.0 |
| رفع مشکل | کرش 13.6.0 روی اندروید 17 / SDK 37 هنگام شروع اشکال‌زدایی بی‌سیم |

### چه چیزی نسبت به نسخه اصلی تغییر کرده

در کل شش تغییر. بقیه کد همان 13.7.0 اصلی و دست‌نخورده است.

#### ۱. رفع کرش — `AdbDialogFragment`

نسخه اصلی هنگام نمایش پنجره «شروع با اشکال‌زدایی بی‌سیم»، مقادیر `adb_wifi_enabled`، `adb_enabled` و `adb_allowed_connection_time` را در تنظیمات سیستمی می‌نویسد.

اندروید 17 (SDK 37) این نوشتن را به صلاحیت `MANAGE_DEBUGGING` منتقل کرده است، در حالی که برنامه فقط `WRITE_SECURE_SETTINGS` دارد. بنابراین نوشتن، استثنای `SecurityException` ایجاد می‌کند، هیچ‌کس آن را نمی‌گیرد و کل برنامه از کار می‌افتد — همان «دکمه شروع را می‌زنم، برنامه بسته می‌شود».

این نسخه سه خط نوشتن را داخل try-catch گذاشته است: اگر نوشتن ممکن نباشد فقط در لاگ ثبت می‌شود و برنامه ادامه می‌دهد، **و رابط کاربری دیگر کرش نمی‌کند**. این فقط یک تسهیل برای روشن‌کردن خودکار اشکال‌زدایی بی‌سیم بود و شکست آن مانع روشن‌کردن دستی نیست.

#### ۲. رفع کرش — `BootCompleteReceiver`

شروع هنگام بوت از همان مسیر نوشتن استفاده می‌کند و گیرنده را هم از کار می‌انداخت.

این نسخه: همان try-catch، به‌علاوه بررسی mDNS پس از بوت اکنون **تا ۴ بار تلاش مجدد می‌کند، هر بار ۸ ثانیه**، به‌جای یک اسکن ۳ ثانیه‌ای و تسلیم فوری. کندی اتصال Wi-Fi یا تأخیر در گرفتن آدرس DHCP دیگر به معنای شکست فوری نیست.

#### ۳. برند Mafly

- نام برنامه: `Shizuku` ← **`Shizuku-Mafly`**
- آیکون: لوگوی شما، برای همه چگالی‌ها (۴۸/۷۲/۹۶/۱۴۴/۱۹۲ پیکسل) + آیکون تطبیقی (۱۰۸dp) + بنر Android TV
- در لانچر با نام و آیکون کاملاً متفاوت از نسخه رسمی دیده می‌شود

#### ۴. بخش جدید «Mafly» در تنظیمات

در نسخه اصلی وجود ندارد. هر مورد مستقیماً باز می‌شود:

| مورد | نشانی |
|---|---|
| مخزن GitHub | https://github.com/mhmdxahmd/mafly |
| کانال تلگرام | https://t.me/flymaf |
| گروه تلگرام | https://t.me/+vBTBjfJsag4xYmRk |
| وب‌سایت رسمی | https://maflya.com/ |
| ایمیل | x@maflya.com |

همه لینک‌ها در یک فایل `MaflyLinks.kt` هستند، پس تغییر بعدی فقط ویرایش یک فایل است.

#### ۵. پنجره «درباره»

لینک کد منبع به مخزن شما اشاره می‌کند نه `RikkaApps/Shizuku`، به‌همراه یک خط شامل GitHub، تلگرام، وب‌سایت و ایمیل.

#### ۶. ساخت و نسخه

- `versionCode` / `versionName` روی `130701` / `13.7.0-mafly` ثابت شده‌اند و دیگر از تعداد کامیت‌های git محاسبه نمی‌شوند — آرشیو منبع بدون `.git` هم به‌درستی ساخته می‌شود
- نشانی زیرماژول از `git@github.com:...` (SSH) به `https://github.com/...` تغییر کرد تا کسانی که کلید SSH ندارند هم بتوانند کد را بگیرند

#### زبان‌ها

مسیر داخل برنامه: **تنظیمات ← زبان** — 中文 (چینی ساده‌شده)، English، العربية، فارسی، پیروی از سیستم، و بقیه زبان‌های موجود در Shizuku.

همه متن‌های افزوده‌شده (پنج مورد Mafly، خط «درباره»، مستندات) به چینی، انگلیسی، عربی و فارسی ترجمه شده‌اند و چیدمان راست‌به‌چپ درست نمایش داده می‌شود. زبان‌های دیگر به انگلیسی برمی‌گردند.

#### چه چیزی دست نخورده است

منطق اصلی سرویس، ماژول‌های `api` / `server` / `starter` / `shell`، رابط‌های AIDL، اعلامیه‌های دسترسی، نام بسته و مسیر مجوزدهی — همه مطابق نسخه اصلی 13.7.0 هستند. یعنی دقیقاً مثل نسخه رسمی رفتار می‌کند، فقط کرش نمی‌کند و برند شما را دارد.

### مقایسه سریع

| | رسمی 13.6.0 | اصلی 13.7.0 | این نسخه 13.7.0-mafly |
|---|---|---|---|
| اندروید 17، زدن «شروع» | **کرش** | کد اصلی | **بدون کرش** (فقط در لاگ ثبت می‌شود) |
| شروع هنگام بوت | کرش گیرنده، یک اسکن ۳ ثانیه‌ای | کد اصلی | بدون کرش، ۴ تلاش × ۸ ثانیه |
| نام / آیکون | Shizuku / آیکون رسمی | همان | **Shizuku-Mafly / لوگوی شما** |
| لینک‌های برند در تنظیمات | ندارد | ندارد | **۵ مورد (GitHub/تلگرام/گروه/سایت/ایمیل)** |
| لینک منبع در «درباره» | مخزن اصلی | مخزن اصلی | **مخزن شما + اطلاعات تماس** |
| نام بسته | `moe.shizuku.privileged.api` | همان | همان (اول رسمی را حذف کنید) |
| شماره نسخه | 1086 | اصلی | **130701** |
| ساخت بدون git | — | نیاز به اطلاعات git | **استخراج و ساخت** |

### نصب (فقط با گوشی)

۱. **ابتدا Shizuku رسمی را حذف کنید.** امضا متفاوت است؛ بدون حذف، پیام «برنامه نصب نشد» می‌آید. دسترسی‌های قبلی پاک می‌شوند و باید یک‌بار دیگر داده شوند.
۲. فایل `Shizuku-Mafly-13.7.0.apk` را نصب کنید و اجازه نصب از منابع ناشناس را بدهید.
۳. **گزینه‌های توسعه‌دهنده ← اشکال‌زدایی بی‌سیم** را باز کنید و دستی روشنش کنید (اندروید 17 اجازه نمی‌دهد برنامه این کار را بکند — همان مرحله‌ای که نسخه اصلی کرش می‌کرد).
۴. Shizuku-Mafly را باز کنید ← «شروع با اشکال‌زدایی بی‌سیم» ← «جفت‌سازی».
۵. در صفحه اشکال‌زدایی بی‌سیم سیستم روی «جفت‌سازی دستگاه با کد» بزنید و کد ۶ رقمی را در برنامه وارد کنید.
۶. برگردید و «شروع» را بزنید. وقتی سرویس در حال اجرا نشان داده شد، تمام است.
۷. دسترسی Shizuku را دوباره به برنامه‌هایی که لازم دارند بدهید.

> **پس از راه‌اندازی مجدد گوشی**: اشکال‌زدایی بی‌سیم خودکار خاموش می‌شود. دوباره روشنش کنید و یک‌بار «شروع» را بزنید. این محدودیت اندروید 17 است، نه اشکال این نسخه.

### ساخت توسط خودتان

پیش‌نیازها:

- JDK **21**
- Android SDK **Platform 36** + **Build-Tools 36.0.0**
- NDK **29.0.13113456**
- CMake **3.31.0**

```bash
git clone --recursive https://github.com/mhmdxahmd/mafly.git
cd mafly
./gradlew assembleRelease
```

> به `--recursive` توجه کنید: ماژول `api` زیرماژول است و بدون آن ساخت شکست می‌خورد.

خروجی: `manager/build/outputs/apk/release/`

امضا: فایل `signing.properties` را در ریشه پروژه بگذارید:

```properties
KEYSTORE_FILE=../your.jks
KEYSTORE_PASSWORD=رمز_شما
KEYSTORE_ALIAS=نام_مستعار
KEYSTORE_ALIAS_PASSWORD=رمز_شما
```

بدون این فایل، ساخت از امضای debug استفاده می‌کند — قابل نصب است، اما نمی‌تواند نسخه رسمی را به‌روزرسانی کند.

محل تغییرها (همه داخل `manager/`):

| مورد | فایل |
|---|---|
| نام برنامه | `src/main/res/values/strings.xml` (`app_name`) |
| آیکون | `src/main/res/mipmap-*/ic_launcher*.png` و `drawable-v26/ic_launcher.xml` |
| لینک‌ها | `src/main/java/moe/shizuku/manager/MaflyLinks.kt` |
| موارد تنظیمات | `src/main/res/xml/settings.xml` + `settings/SettingsFragment.kt` |
| پنجره درباره | `src/main/res/layout/about_dialog.xml` + `home/HomeActivity.kt` |
| نسخه | `build.gradle` در ریشه (`versionCode` / `versionName`) |

### محدودیت‌های شناخته‌شده

- **شروع هنگام بوت**: اکنون بی‌خطر شکست می‌خورد و ۴ بار تلاش می‌کند، اما همچنان نیاز دارد که اشکال‌زدایی بی‌سیم بعد از راه‌اندازی مجدد روشن باشد.
- **کرش بلافاصله پس از باز کردن برنامه** (نه با زدن «شروع»): این یک NPE دیگر در `UserService` در زنجیره راه‌اندازی است که حلش به root (KernelSU / Magisk) یا اصلاح upstream نیاز دارد؛ این نسخه به آن دست نزده است.
- بسته با موفقیت ساخته شده، تأیید امضا را پاس کرده و هر دو وصله در کد موجود است — اما «روی گوشی شما واقعاً کرش نمی‌کند» به یک آزمایش واقعی روی دستگاه شما نیاز دارد.

### نکات انتشار

- کد منبع تحت **Apache License 2.0** است: توزیع و تغییر آزاد، فقط فایل `LICENSE` را نگه دارید.
- فایل `NOTICE` با شرح تغییرات را نگه دارید (ضمیمه شده).
- فایل keystore و رمزهایش را در مخزن نگذارید.
- بسته‌های امضاشده با کلیدهای مختلف روی هم نصب **نمی‌شوند**.
- فایل APK را به‌عنوان ضمیمه Release منتشر کنید، نه داخل درخت git.

### پیوندها

- GitHub: https://github.com/mhmdxahmd/mafly
- کانال تلگرام: https://t.me/flymaf
- گروه تلگرام: https://t.me/+vBTBjfJsag4xYmRk
- وب‌سایت: https://maflya.com/
- ایمیل: x@maflya.com

پروژه اصلی: Shizuku by RikkaApps — https://github.com/RikkaApps/Shizuku
