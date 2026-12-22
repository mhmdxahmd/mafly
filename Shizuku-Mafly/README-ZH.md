# Shizuku 13.7.0 — Android 17 闪退修复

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
