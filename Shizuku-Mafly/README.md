# Shizuku 13.7.0 — Android 17 闪退修复

**中文** · [English](#english) · [العربية](#العربية) · [فارسی](#فارسی)

> 基于 Shizuku 13.7.0 上游源码（Apache License 2.0）构建。本版只做一件事：修掉 **13.6.0 在 Android 17 上点「启动」必闪退** 的问题。

| 项目 | 值 |
|---|---|
| 源码基线 | Shizuku 13.7.0（RikkaApps，Apache 2.0） |
| 版本 | 13.7.0 / versionCode `130701` |
| 包名 | `moe.shizuku.privileged.api`（与官方相同，安装前先卸载官方版） |
| 修复目标 | Android 17（SDK 37） |
| 改动文件 | 2 个（其余代码与上游 13.7.0 一致） |

---

## 中文

[**中文**](#中文) · [English](#english) · [العربية](#العربية) · [فارسی](#فارسی)

### 问题现象

- Android 17 手机上跑 13.6.0，点「通过无线调试启动」，弹窗刚出来或者刚点确认，App 直接消失。
- 再打开还是崩，服务从来没真正起来过。
- 重启手机也一样：开机自启那条路会把接收器崩掉，logcat 里能看到 `SecurityException`。

### 根因：不是服务坏了，是多写了一行设置

13.6.0 在弹出「通过无线调试启动」对话框时，会顺手往系统全局设置里写三个值，目的是「替用户把无线调试开关打开」：

```java
Settings.Global.putInt(cr, "adb_wifi_enabled", 1);
Settings.Global.putInt(cr, Settings.Global.ADB_ENABLED, 1);
Settings.Global.putLong(cr, "adb_allowed_connection_time", 0L);
```

Android 17（SDK 37）改了这条路的权限门槛：这类写入从 `WRITE_SECURE_SETTINGS` 提到了 `MANAGE_DEBUGGING`。Shizuku 只持有前者（后者普通应用根本申请不到），于是这三行直接抛 `SecurityException`。

而这段代码没有 try-catch，异常抛在弹窗按钮的回调里，没人接 → 未捕获异常 → 进程被杀 → 表现出来就是「点一下就闪退」。

所以崩的并不是启动服务本身，而是启动前这次「顺手帮你开无线调试」的写入。服务、ADB 连接、授权逻辑都没问题，只是被这一行会抛异常的代码挡住，走不到后面。

### 修复一：`AdbDialogFragment` 写入加保护

把这三行包进 try-catch，写不进去就记一条日志跳过：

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

效果：写不进去就跳过这一步，弹窗、配对、启动流程照常往下走。你手动在「开发者选项 → 无线调试」里打开开关就行 —— Android 17 本来也要求你手动开。

### 修复二：`BootCompleteReceiver` 同样处理 + 重试

开机自启走的 `adbStart()` 是同一组写入，同样会把接收器崩掉，所以加了同样的 try-catch。

另外把开机后的 mDNS 探测改成重试：原来是「扫 3 秒，扫不到就放弃」，现在是 **最多 4 轮，每轮等 8 秒**（`repeat(4) { … latch.await(8, TimeUnit.SECONDS) }`）。开机后 Wi-Fi 关联、DHCP 拿地址、adbd 广播 mDNS 经常超过 3 秒，一次失败就收手，正是「重启后服务迟迟不自己起来」的原因之一。

`goAsync()` 和 `finally { pending.finish() }` 保留着，接收器不会因为耗时被系统提前回收。

### 改动范围

只有两个文件：

- `manager/src/main/java/moe/shizuku/manager/home/AdbDialogFragment.kt`
- `manager/src/main/java/moe/shizuku/manager/receiver/BootCompleteReceiver.kt`

核心服务逻辑、`api` / `server` / `starter` / `shell` 模块、AIDL 接口、权限声明、包名、授权流程 —— 全部与上游 13.7.0 一致，一个字节没动。

### 对比

| | 官方 13.6.0 | 本版 13.7.0 |
|---|---|---|
| Android 17 点「启动」 | **闪退** | **不崩**，写入失败只记日志 |
| 崩在哪 | 未捕获的 `SecurityException` | try-catch 兜住 |
| 开机自启 | 接收器崩掉 | 不崩，4 轮 × 8 秒重试 |
| 服务 / ADB / 授权逻辑 | 原样 | 与上游 13.7.0 相同 |

### 安装

1. **先卸载官方 Shizuku**。签名不同，不卸载会提示「应用未安装」；卸载后原有授权会清空，需要重新授权一次。
2. 安装本版 APK，允许「安装未知应用」。
3. 打开 **开发者选项 → 无线调试**，手动打开（Android 17 不允许 App 替你开，这正是原版崩掉的那一步）。
4. 打开 App → 点「通过无线调试启动」→ 点「配对」。
5. 系统无线调试页面点「使用配对码配对设备」，把 6 位配对码填进 App。
6. 返回 App 点「启动」，状态显示服务在跑就成了。
7. 回到需要用 Shizuku 的 App 里重新授权。

> **重启手机后**：无线调试会自动关闭，重新打开一次再点「启动」。这是 Android 17 的限制，跟本版无关。

### 自己编译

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

> `--recursive` 别省，`api` 是子模块，不拉子模块编不过。

产物在 `manager/build/outputs/apk/release/`。

签名：项目根目录放 `signing.properties`

```properties
KEYSTORE_FILE=../your.jks
KEYSTORE_PASSWORD=你的密码
KEYSTORE_ALIAS=你的别名
KEYSTORE_ALIAS_PASSWORD=你的密码
```

没有这个文件时会自动退回 debug 签名 —— 能装，但没法覆盖官方版。

### 已知限制

- **开机自启**：已改成失败不崩 + 重试 4 轮，但前提是重启时无线调试还开着（Android 17 重启会关掉它）。
- **一打开 App 就闪退**（不是点启动才崩）：那是另一处 `UserService` 的空指针，除了 root（KernelSU / Magisk）只能等上游修，本版没动那部分。
- 本包编译通过、签名校验通过、两处补丁都能在 dex 里查到；但「装到你的机器上真的不崩」还是要你自己跑一遍才算数。

### 许可

源码遵循 **Apache License 2.0**，可自由分发与修改，保留 `LICENSE` 与 `NOTICE` 即可。不要把 keystore 和密码提交进仓库；不同密钥签名的 APK 不能互相覆盖安装。

原项目：Shizuku by RikkaApps — https://github.com/RikkaApps/Shizuku

---

## English

[中文](#中文) · [**English**](#english) · [العربية](#العربية) · [فارسی](#فارسی)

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

---

## العربية

[中文](#中文) · [English](#english) · [**العربية**](#العربية) · [فارسی](#فارسی)

### الأعراض

- على أندرويد 17، إصدار Shizuku 13.6.0 يُغلق فورًا عند الضغط على «التشغيل عبر التصحيح اللاسلكي»: تظهر النافذة ثم يختفي التطبيق.
- إعادة فتحه لا تُجدي، والخدمة لا تعمل إطلاقًا.
- وبعد إعادة تشغيل الهاتف يحدث الشيء نفسه: مستقبِل التشغيل التلقائي ينهار أيضًا، ويظهر `SecurityException` في سجل النظام.

### السبب الجذري: كتابة إعدادات زائدة، وليس خللًا في الخدمة

عند عرض نافذة التصحيح اللاسلكي، يكتب الإصدار 13.6.0 ثلاث قيم في إعدادات النظام العامة، بهدف «تشغيل التصحيح اللاسلكي نيابةً عنك»:

```java
Settings.Global.putInt(cr, "adb_wifi_enabled", 1);
Settings.Global.putInt(cr, Settings.Global.ADB_ENABLED, 1);
Settings.Global.putLong(cr, "adb_allowed_connection_time", 0L);
```

أندرويد 17 (SDK 37) رفع شرط الصلاحية لهذا المسار تحديدًا: انتقلت هذه الكتابات من `WRITE_SECURE_SETTINGS` إلى `MANAGE_DEBUGGING`. والتطبيق يملك الأولى فقط (الثانية لا يستطيع تطبيق عادي طلبها أصلًا)، لذلك تُطلق الأسطر الثلاثة استثناء `SecurityException`.

ولم يكن هناك try-catch حولها. يُطلق الاستثناء داخل رد نداء زر النافذة، ولا أحد يلتقطه، فيُقتل التطبيق — وهذا ما تراه كـ«إغلاق فوري».

إذًا الانهيار ليس في تشغيل الخدمة، بل في كتابة إعدادات اختيارية تسبقه. منطق الخدمة واتصال ADB والتفويض سليمة كلها، لكن التنفيذ لا يصل إليها.

### الإصلاح الأول — حماية الكتابة في `AdbDialogFragment`

تغليف الأسطر الثلاثة بـ try-catch، وعند الفشل يُسجَّل تحذير ويُكمَل العمل:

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

النتيجة: إذا رُفضت الكتابة تُخطّى هذه الخطوة، وتستمر النافذة والاقتران والتشغيل بشكل طبيعي. تُشغّل المفتاح يدويًا من **خيارات المطوّر ← التصحيح اللاسلكي**، وهذا ما يطلبه أندرويد 17 على أي حال.

### الإصلاح الثاني — المعالجة نفسها في `BootCompleteReceiver` مع إعادة المحاولة

التشغيل التلقائي عند الإقلاع (`adbStart()`) يستخدم الكتابات نفسها وكان يُسقط المستقبِل أيضًا، فأُضيف إليه نفس try-catch.

كما أصبح فحص mDNS بعد الإقلاع يعيد المحاولة: بدلًا من «فحص ٣ ثوانٍ ثم استسلام»، صار **حتى ٤ محاولات، ٨ ثوانٍ لكل واحدة** (`repeat(4) { … latch.await(8, TimeUnit.SECONDS) }`). فبعد الإقلاع يستغرق ارتباط Wi-Fi والحصول على عنوان DHCP وبثّ adbd عبر mDNS أكثر من ٣ ثوانٍ غالبًا، والاستسلام بعد محاولة واحدة أحد أسباب عدم إقلاع الخدمة تلقائيًا.

وتم الإبقاء على `goAsync()` و`finally { pending.finish() }` كي لا يُسحب المستقبِل مبكرًا.

### نطاق التغيير

ملفان فقط:

- `manager/src/main/java/moe/shizuku/manager/home/AdbDialogFragment.kt`
- `manager/src/main/java/moe/shizuku/manager/receiver/BootCompleteReceiver.kt`

منطق الخدمة الأساسي ووحدات `api` / `server` / `starter` / `shell` وواجهات AIDL وتعريفات الصلاحيات واسم الحزمة ومسار التفويض — كلها مطابقة للنسخة الأصلية 13.7.0 دون أي تغيير.

### مقارنة سريعة

| | الرسمي 13.6.0 | هذا الإصدار 13.7.0 |
|---|---|---|
| أندرويد 17 عند الضغط على «تشغيل» | **إغلاق فوري** | **لا انهيار**، تُسجَّل الكتابة الفاشلة فقط |
| مصدر الانهيار | `SecurityException` غير مُلتقط | مُلتقط بـ try-catch |
| التشغيل عند الإقلاع | انهيار المستقبِل | بلا انهيار، ٤ محاولات × ٨ ثوانٍ |
| الخدمة / ADB / التفويض | كما هي | مطابقة للنسخة الأصلية 13.7.0 |

### التثبيت

1. **أزل Shizuku الرسمي أولًا.** التوقيع مختلف، وبدون الإزالة ستظهر رسالة «لم يتم تثبيت التطبيق». الإزالة تُلغي التفويضات السابقة، فستحتاج إلى تفويض مرة أخرى.
2. ثبّت حزمة هذا الإصدار، مع السماح بتثبيت التطبيقات من مصادر غير معروفة.
3. افتح **خيارات المطوّر ← التصحيح اللاسلكي** وشغّله يدويًا (أندرويد 17 لا يسمح للتطبيق بذلك، وهذه بالضبط الخطوة التي كانت تُنهي التطبيق).
4. افتح التطبيق ← «التشغيل عبر التصحيح اللاسلكي» ← «الاقتران».
5. في شاشة النظام اضغط «اقتران الجهاز برمز» وأدخل الرمز المكوّن من ٦ أرقام في التطبيق.
6. ارجع واضغط «تشغيل». إذا ظهرت الخدمة تعمل فقد انتهيت.
7. أعد منح صلاحية Shizuku للتطبيقات التي تحتاجها.

> **بعد إعادة تشغيل الهاتف**: يُغلق التصحيح اللاسلكي تلقائيًا. أعد تشغيله ثم اضغط «تشغيل» مرة أخرى. هذا قيد في أندرويد 17 وليس خللًا في هذا الإصدار.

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

> لا تحذف `--recursive`: الوحدة `api` وحدة فرعية، والبناء يفشل بدونها.

الناتج في `manager/build/outputs/apk/release/`.

التوقيع: أنشئ ملف `signing.properties` في جذر المشروع

```properties
KEYSTORE_FILE=../your.jks
KEYSTORE_PASSWORD=كلمة_المرور
KEYSTORE_ALIAS=الاسم_المستعار
KEYSTORE_ALIAS_PASSWORD=كلمة_المرور
```

بدون هذا الملف يعود البناء إلى توقيع debug — قابل للتثبيت لكنه لا يستطيع التحديث فوق النسخة الرسمية.

### قيود معروفة

- **التشغيل عند الإقلاع**: لم يعد ينهار ويعيد المحاولة ٤ مرات، لكن بشرط أن يكون التصحيح اللاسلكي ما زال مُشغَّلًا عند الإقلاع (أندرويد 17 يغلقه عند إعادة التشغيل).
- **انهيار فور فتح التطبيق** (لا عند الضغط على «تشغيل»): هذا مؤشر فارغ آخر في `UserService`، ولا يُعالج إلا بالروت (KernelSU / Magisk) أو بانتظار إصلاح من المصدر. هذا الإصدار لا يمسّ ذلك الجزء.
- الحزمة تُبنى بنجاح وتوقيعها سليم والرقعتان موجودتان في dex — لكن «هل تتوقف عن الانهيار على جهازك فعلًا» يحتاج تشغيلًا واحدًا منك.

### الترخيص

المصدر تحت **Apache License 2.0**: التوزيع والتعديل حرّان مع الإبقاء على `LICENSE` و`NOTICE`. لا تُودِع ملفات keystore أو كلمات المرور؛ والحزم الموقّعة بمفاتيح مختلفة لا يمكنها التحديث فوق بعضها.

المشروع الأصلي: Shizuku by RikkaApps — https://github.com/RikkaApps/Shizuku

---

## فارسی

[中文](#中文) · [English](#english) · [العربية](#العربية) · [**فارسی**](#فارسی)

### نشانهٔ مشکل

- روی اندروید ۱۷، نسخهٔ 13.6.0 به‌محض زدن «شروع با اشکال‌زدایی بی‌سیم» بسته می‌شود؛ پنجره ظاهر می‌شود و برنامه ناپدید می‌شود.
- بازکردن دوباره هم فایده ندارد؛ سرویس هیچ‌وقت بالا نمی‌آید.
- بعد از ری‌استارت هم همین است: گیرندهٔ اجرای خودکار هنگام روشن‌شدن هم کرش می‌کند و در لاگ `SecurityException` دیده می‌شود.

### ریشهٔ مشکل: یک نوشتن اضافی در تنظیمات، نه خرابی سرویس

نسخهٔ 13.6.0 هنگام نمایش پنجرهٔ اشکال‌زدایی بی‌سیم، سه مقدار را در تنظیمات سراسری سیستم می‌نویسد تا «به‌جای شما اشکال‌زدایی بی‌سیم را روشن کند»:

```java
Settings.Global.putInt(cr, "adb_wifi_enabled", 1);
Settings.Global.putInt(cr, Settings.Global.ADB_ENABLED, 1);
Settings.Global.putLong(cr, "adb_allowed_connection_time", 0L);
```

اندروید ۱۷ (SDK 37) دقیقاً شرط دسترسی همین مسیر را بالا برد: این نوشتن‌ها از `WRITE_SECURE_SETTINGS` به `MANAGE_DEBUGGING` منتقل شدند. برنامه فقط اولی را دارد (دومی را یک برنامهٔ عادی حتی نمی‌تواند درخواست کند)، پس این سه خط `SecurityException` می‌اندازند.

و دور این کد try-catch نبود. استثنا داخل callback دکمهٔ پنجره پرتاب می‌شود، کسی نمی‌گیردش، فرایند کشته می‌شود — و همین چیزی است که به‌صورت «می‌زنم و بسته می‌شود» دیده می‌شود.

پس کرش در راه‌اندازی سرویس نیست؛ در یک نوشتن اختیاری پیش از آن است. منطق سرویس، اتصال ADB و مسیر مجوزدهی همگی سالم‌اند، فقط اجرا هرگز به آن‌ها نمی‌رسد.

### اصلاح اول — محافظت از نوشتن در `AdbDialogFragment`

سه خط داخل try-catch گذاشته شد؛ در صورت شکست فقط لاگ می‌شود و کار ادامه می‌یابد:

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

نتیجه: اگر نوشتن رد شود، همان مرحله رد می‌شود و پنجره، جفت‌سازی و شروع به‌طور عادی ادامه پیدا می‌کنند. کلید را خودتان از **گزینه‌های توسعه‌دهنده ← اشکال‌زدایی بی‌سیم** روشن می‌کنید — اندروید ۱۷ هم همین را می‌خواهد.

### اصلاح دوم — همان محافظت در `BootCompleteReceiver` به‌همراه تلاش دوباره

اجرای خودکار هنگام روشن‌شدن (`adbStart()`) از همان نوشتن‌ها استفاده می‌کند و گیرنده را هم می‌کشت، پس همان try-catch به آن اضافه شد.

همچنین جست‌وجوی mDNS پس از بوت حالا دوباره تلاش می‌کند: به‌جای «سه ثانیه جست‌وجو و رهاکردن»، **حداکثر ۴ دور، هر دور ۸ ثانیه** (`repeat(4) { … latch.await(8, TimeUnit.SECONDS) }`). بعد از بوت، اتصال Wi-Fi، گرفتن آدرس DHCP و انتشار mDNS توسط adbd غالباً بیش از سه ثانیه طول می‌کشند و رهاکردن پس از یک تلاش یکی از دلایل بالا نیامدن خودکار سرویس است.

`goAsync()` و `finally { pending.finish() }` حفظ شده‌اند تا گیرنده زودتر از موعد بازیافت نشود.

### دامنهٔ تغییرات

فقط دو فایل:

- `manager/src/main/java/moe/shizuku/manager/home/AdbDialogFragment.kt`
- `manager/src/main/java/moe/shizuku/manager/receiver/BootCompleteReceiver.kt`

منطق اصلی سرویس، ماژول‌های `api` / `server` / `starter` / `shell`، رابط‌های AIDL، اعلان مجوزها، نام بسته و مسیر مجوزدهی — همه با نسخهٔ بالادست 13.7.0 یکسان‌اند و یک بایت تغییر نکرده‌اند.

### مقایسهٔ سریع

| | رسمی 13.6.0 | این نسخه 13.7.0 |
|---|---|---|
| اندروید ۱۷، زدن «شروع» | **بسته می‌شود** | **کرش نمی‌کند**، نوشتن ناموفق فقط لاگ می‌شود |
| محل کرش | `SecurityException` گرفته‌نشده | گرفته‌شده با try-catch |
| اجرای خودکار در بوت | کرش گیرنده | بدون کرش، ۴ تلاش × ۸ ثانیه |
| سرویس / ADB / مجوزدهی | بدون تغییر | یکسان با بالادست 13.7.0 |

### نصب

1. **اول Shizuku رسمی را حذف کنید.** امضا متفاوت است؛ بدون حذف، پیام «برنامه نصب نشد» می‌گیرید. حذف، مجوزهای قبلی را پاک می‌کند و باید یک‌بار دیگر مجوز بدهید.
2. بستهٔ این نسخه را نصب کنید و اجازهٔ نصب از منابع نامشخص را بدهید.
3. **گزینه‌های توسعه‌دهنده ← اشکال‌زدایی بی‌سیم** را باز کنید و دستی روشنش کنید (اندروید ۱۷ اجازه نمی‌دهد برنامه این کار را بکند؛ همان مرحله‌ای است که نسخهٔ قبلی را می‌کشت).
4. برنامه را باز کنید ← «شروع با اشکال‌زدایی بی‌سیم» ← «جفت‌سازی».
5. در صفحهٔ سیستم «جفت‌سازی دستگاه با کد» را بزنید و کد ۶ رقمی را در برنامه وارد کنید.
6. برگردید و «شروع» را بزنید. وقتی سرویس در حال اجرا نشان داده شد، تمام است.
7. در برنامه‌هایی که به Shizuku نیاز دارند مجوز را دوباره بدهید.

> **بعد از ری‌استارت گوشی**: اشکال‌زدایی بی‌سیم خودکار خاموش می‌شود. دوباره روشنش کنید و یک‌بار «شروع» را بزنید. این محدودیت اندروید ۱۷ است، نه ایراد این نسخه.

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

> `--recursive` را حذف نکنید: ماژول `api` زیرماژول است و بدون آن ساخت شکست می‌خورد.

خروجی: `manager/build/outputs/apk/release/`

امضا: فایل `signing.properties` را در ریشهٔ پروژه بسازید

```properties
KEYSTORE_FILE=../your.jks
KEYSTORE_PASSWORD=رمز_شما
KEYSTORE_ALIAS=نام_مستعار
KEYSTORE_ALIAS_PASSWORD=رمز_شما
```

بدون این فایل، ساخت به امضای debug برمی‌گردد — نصب می‌شود ولی نمی‌تواند روی نسخهٔ رسمی به‌روزرسانی شود.

### محدودیت‌های شناخته‌شده

- **اجرای خودکار در بوت**: دیگر کرش نمی‌کند و ۴ بار تلاش می‌کند، اما به شرطی که اشکال‌زدایی بی‌سیم هنگام بوت روشن باشد (اندروید ۱۷ با ری‌استارت خاموشش می‌کند).
- **کرش بلافاصله پس از باز کردن برنامه** (نه با زدن «شروع»): این یک null pointer دیگر در `UserService` است و جز با روت (KernelSU / Magisk) فقط با اصلاح بالادست حل می‌شود؛ این نسخه به آن دست نزده است.
- بسته ساخته می‌شود، امضا معتبر است و هر دو وصله در dex هست — اما «واقعاً روی دستگاه شما کرش نمی‌کند» یک‌بار اجرای خودتان را می‌خواهد.

### مجوز

کد زیر **Apache License 2.0** است: توزیع و تغییر آزاد، با نگه‌داشتن `LICENSE` و `NOTICE`. فایل keystore و رمزها را در مخزن نگذارید؛ بسته‌های با امضای متفاوت روی هم به‌روزرسانی نمی‌شوند.

پروژهٔ اصلی: Shizuku by RikkaApps — https://github.com/RikkaApps/Shizuku
