# MAFLYA HTTP / SOCKS5 / Telegram / VPNGate / Cloudflare 节点资源库

欢迎使用 MAFLYA 节点资源库。此 README 用作长期文件目录与使用说明，不作为版本更新日志。目录清单覆盖本资源目录的全部已知文件与子目录；某个文件本轮未更新时仍保留用途、格式和 RAW 路径说明。

## 官方入口
- 网站导航：https://www.maflya.com
- Telegram 频道：https://t.me/flymaf
- 机场入口：https://fo.maflya.com

## 当前已生成并成功发布的文件

| 文件路径 | 用途与格式 | 原始数据直链 |
|---|---|---|
| `all-nodes-generated.yaml` | VPNGate OpenVPN 节点的 Mihomo YAML 配置。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/all-nodes-generated.yaml) |
| `anytls.txt` | 仅包含 anytls 协议的独立节点文件；带可用/不可用/待检测统计及 MAFLYA 宣传头。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/anytls.txt) |
| `cf-local-optimizer.py` | Windows 本地网络测速程序；在用户自己的电脑上绑定候选 IP、保留 HTTPS SNI 并生成本地 TXT / 报告 / CSV。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/cf-local-optimizer.py) |
| `http.txt` | 仅包含最近测速通过的 HTTP/HTTPS 代理节点。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/http.txt) |
| `HTTPandSocks5-live.txt` | HTTP/HTTPS 与 SOCKS5 合并可用节点，保留协议、认证信息和节点备注。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/HTTPandSocks5-live.txt) |
| `httpsocks5node.yaml` | 可直接导入 Mihomo / Clash Meta 的 HTTP、HTTPS 与 SOCKS5 配置；YAML 来源节点尽量保留 TLS、SNI、认证和其他兼容参数。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/httpsocks5node.yaml) |
| `hysteria.txt` | 仅包含 hysteria 协议的独立节点文件；带可用/不可用/待检测统计及 MAFLYA 宣传头。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/hysteria.txt) |
| `hysteria2.txt` | 仅包含 hysteria2 协议的独立节点文件；带可用/不可用/待检测统计及 MAFLYA 宣传头。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/hysteria2.txt) |
| `readme.md` | 资源文件；按文件扩展名和所在子目录读取。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/readme.md) |
| `README.md` | Markdown：本目录全部文件、子目录、格式与用途说明。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/README.md) |
| `socks.txt` | 仅包含 socks 协议的独立节点文件；带可用/不可用/待检测统计及 MAFLYA 宣传头。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/socks.txt) |
| `socks5.txt` | 仅包含最近测速通过的 SOCKS5 代理节点。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/socks5.txt) |
| `ss.txt` | 仅包含 ss 协议的独立节点文件；带可用/不可用/待检测统计及 MAFLYA 宣传头。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/ss.txt) |
| `ssr.txt` | 仅包含 ssr 协议的独立节点文件；带可用/不可用/待检测统计及 MAFLYA 宣传头。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/ssr.txt) |
| `submix.txt` | 自动采集的 VLESS、VMess、Trojan、SS、SSR、Hysteria2、Hysteria、TUIC、AnyTLS、SOCKS 混合订阅节点；含可用、不可用及待检测分区。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/submix.txt) |
| `tg-third-http-proxy-list.txt` | 独立 HTTP/HTTPS 节点目录，逐条显示节点 IP:端口、协议、服务器测速延迟；仅供支持 HTTP/HTTPS 代理的客户端使用，不能作为 Telegram 原生 SOCKS5 导入。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/tg-third-http-proxy-list.txt) |
| `tg-third-socks5-proxy-list.txt` | 独立 SOCKS5 节点目录；每个节点包含 IP:端口、服务器测速延迟，以及 https://t.me/socks 和 tg://socks 两种 Telegram 一键导入链接。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/tg-third-socks5-proxy-list.txt) |
| `tgthirdproxy.txt` | 兼容旧版的 Telegram 第三方 SOCKS5 总清单；保留原文件名和原访问入口。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/tgthirdproxy.txt) |
| `trojan.txt` | 仅包含 trojan 协议的独立节点文件；带可用/不可用/待检测统计及 MAFLYA 宣传头。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/trojan.txt) |
| `tuic.txt` | 仅包含 tuic 协议的独立节点文件；带可用/不可用/待检测统计及 MAFLYA 宣传头。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/tuic.txt) |
| `vless.txt` | 仅包含 vless 协议的独立节点文件；带可用/不可用/待检测统计及 MAFLYA 宣传头。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/vless.txt) |
| `vmess.txt` | 仅包含 vmess 协议的独立节点文件；带可用/不可用/待检测统计及 MAFLYA 宣传头。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/vmess.txt) |
| `VPNGate-All.ovpn` | 合并 remote 的单个 OpenVPN 配置示例；沿用首个节点的证书和密钥。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/VPNGate-All.ovpn) |
| `VPNGate.ovpn.zip` | 同时包含 ovpn/regions/ 地区汇总 OVPN 与 ovpn/nodes/ 每节点独立 OVPN；地区汇总仅合并认证材料一致的节点。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/VPNGate.ovpn.zip) |
| `VPNGate.txt` | VPNGate 获取到的 OpenVPN 节点原始清单；获取不代表连接测试通过。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/VPNGate.txt) |
| `yamltohttpsocks5.txt` | 将已启用 YAML 来源中的 HTTP、HTTPS、SOCKS5、SOCKS5H 节点转换为 URI；其他协议明确跳过。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/yamltohttpsocks5.txt) |
| `youtube.m3u` | YouTube 新闻频道及其他频道/节目 M3U 播放清单，可导入支持 M3U 的 IPTV 播放器。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/youtube.m3u) |
| `youtube.m3u8` | YouTube 新闻频道及其他频道/节目 UTF-8 M3U8 播放清单，可导入支持 M3U8 的 IPTV 播放器。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/youtube.m3u8) |
| `youtube.txt` | YouTube 新闻频道及其他频道/节目 TXT 播放清单，内容为 M3U 文本结构，包含频道名称、分组、标识与播放地址。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/youtube.txt) |
| `youtube.xmltv` | YouTube 频道及节目 XMLTV 电子节目指南，提供频道与节目单信息，供支持 XMLTV 的播放器匹配显示。 | [RAW](https://raw.githubusercontent.com/mhmdxahmd/mafly/main/MAfly1/HTTPandSocks5-live/youtube.xmltv) |

## 文件使用方法

- **RAW 原始数据直链**：文件清单中的 RAW 链接指向 GitHub raw.githubusercontent.com，可由浏览器直接打开，也可供订阅客户端、自动化脚本或其他程序直接读取；链接路径与当前仓库、分支及目录一致。

- **TXT 节点文件**：使用支持对应协议的客户端导入或复制节点。`http.txt` 只含 HTTP/HTTPS，`socks5.txt` 只含 SOCKS5，`HTTPandSocks5-live.txt` 为合并列表。节点 URI 保留协议及源节点认证信息。
- **第三方 HTTP / SOCKS5 / TG内置代理**：网站打开 `/tgthird`，或在 Telegram 机器人 `@mas5_bot` 私聊发送 `/tgthird`。页面分为 HTTP/HTTPS 与 SOCKS5 两个独立目录，支持分页；每条记录显示真实 IP:端口和服务器最近测速延迟。HTTP/HTTPS 只能用于支持相应协议的客户端，Telegram 原生 SOCKS5 导入不支持 HTTP/HTTPS。SOCKS5 目录提供 `https://t.me/socks` 网页导入和 `tg://socks` 客户端唤起两种链接，点击后由 Telegram 客户端自行连接并显示其本地连接状态。`tgthirdproxy.txt` 为旧版兼容总文件；`tg-third-http-proxy-list.txt` 与 `tg-third-socks5-proxy-list.txt` 是新版分类目录。
- **Mihomo YAML**：将 `httpsocks5node.yaml` 或 `all-nodes-generated.yaml` 导入 Mihomo / Clash Meta；导入前请检查客户端对相应协议字段的支持。
- **OpenVPN 地区配置**：解压 `VPNGate.ovpn.zip`，优先从 `ovpn/regions/` 选择地区汇总 `.ovpn`；如该地区有多个认证分组则分别尝试。`ovpn/nodes/` 保存每个节点独立的原始配置，可导入 OpenVPN Connect 或 OpenVPN GUI。
- **VPNGate-All.ovpn**：这是合并 remote 的示例文件，沿用首个节点的认证材料；不同节点证书/密钥不一致时，不要用它代替 ZIP 中的独立配置。
- **Cloudflare CSV / 报告**：`results.csv` 可用 Excel 打开；报告记录首轮与复测数据，排名只按两轮平均下载速度。
- **YouTube 播放清单**：`youtube.txt` 与 `youtube.m3u` 为 M3U 文本内容，`youtube.m3u8` 为 UTF-8 编码的 M3U8 内容；节目项由 `#EXTINF` 频道信息行及后续播放地址组成，包含新闻频道/节目名称、分组、标识和播放地址。可复制对应 RAW 直链到支持远程播放列表的 IPTV 播放器，或下载后本地导入。`youtube.xmltv` 为 XMLTV 电子节目指南，供兼容播放器关联频道与节目单。
- **多协议 submix 订阅节点**：`submix.txt` 为 VLESS、VMess、Trojan、SS、SSR、Hysteria2、Hysteria、TUIC、AnyTLS、SOCKS 混合清单；`vless.txt`、`vmess.txt`、`trojan.txt`、`ss.txt`、`ssr.txt`、`hysteria2.txt`、`hysteria.txt`、`tuic.txt`、`anytls.txt`、`socks.txt` 分别只含对应协议。文件头包含 UTC+8 生成时间、节点总数、可用/不可用/待检测统计和 MAFLYA 宣传行。可用状态表示 TCP 端口握手成功，不等于协议认证或完整隧道成功；Hysteria / Hysteria2 / TUIC 的 UDP/QUIC 节点需协议级握手。网页 `/submix` 提供全部协议筛选、状态筛选、服务器端单节点 TCP 延迟检测、延迟排名及 TXT / JSON / CSV 导出。

## 第三方 HTTP / SOCKS5 / TG内置代理
第三方代理目录分为 HTTP/HTTPS 与 SOCKS5 两类，按服务器最近一次有效测速延迟排序。HTTP/HTTPS 节点显示 IP:端口与协议，不能伪装成 Telegram SOCKS5 链接；SOCKS5 节点提供 Telegram 网页导入与客户端唤起链接。网页 `/tgthird` 和机器人 `@mas5_bot` 的 `/tgthird` 使用 GitHub 发布的两个分类文件。默认排名采用服务器测速结果；Telegram 客户端连接后的状态由用户自己的 Telegram 客户端显示。

## Cloudflare IP 优选规则
Cloudflare 优选采用 CFData-WEB 风格的候选 IP 直连 HTTPS 持续下载测试：固定候选 IP，SNI/Host 使用 speed.cloudflare.com，最多采样 10 秒或 200MB；两轮均要求 HTTP 200 且速度至少 3 Mbps。每个地区按首轮速度选前 30 个复测，最终按两轮平均速度排序，每个地区最多保留 30 个。地区代码支持 `IP#HK`、`IP,HK`、`HK,IP`、`IP|HK`、`HK|IP` 等格式。

## Telegram 机器人使用说明
机器人：[@mas5_bot](https://t.me/mas5_bot)。发送 `/start` 注册或打开账号，发送 `/help` 查看命令帮助，发送 `/tgthird` 打开第三方代理目录。HTTP 与 SOCKS5 分开查看；SOCKS5 节点可点击网页导入或客户端唤起，随后由 Telegram 客户端自行连接。群组默认关键词为“TG代理”“内置代理”；群内入口先展示本服务自己的 S5 一键代理，再展示公开第三方代理。用户自己的本地网络测速不能由机器人服务器代测；Telegram Bot API 不会向机器人返回 Telegram 客户端内部的代理延迟数值。

## 自动更新说明
第三方反代与 Cloudflare IP 来源按配置周期刷新并测速；VPNGate 节点按来源更新并导出。GitHub 文件按任务生成结果更新；空节点文件会跳过，避免用空文件覆盖旧资源。README 仅在手动发布新功能或资源目录发生变化时更新，不随每六小时例行测速反复改写。

## 重要说明
- TXT / YAML / OVPN 文件表示节点信息已获取或配置已生成，不代表节点当前一定可连接；节点可能过期、被运营商阻断或服务端停止。
- Katabump 缺少 OpenVPN、TUN 或 NET_ADMIN 权限时，不能把 VPNGate 节点描述为已在服务器端建立真实 VPN 隧道。
- 服务器端 Cloudflare 优选测速反映 Katabump 出口网络；它不等于每位用户本地运营商的测速结果。用户本地网络测速需要在用户设备上运行本地测试程序，不能由服务器代测。

- **Cloudflare 测试位置**：管理页面的“服务器端 CF 优选”由 Katabump 出口执行；`cf-local-optimizer.py` 由用户在自己的 Windows / macOS / Linux 电脑运行，结果反映本机当前网络，不会与服务器测试混为一谈。
- **YAML 宣传入口**：文件开头的三条宣传说明是注释，不是代理节点。机场官网、TG 和网站链接没有提供代理服务器地址、端口及认证参数，不能伪造成可连接节点；真实节点均保留原始地址、端口、协议、认证和测速排序。
- **地区 OVPN**：`VPNGate.ovpn.zip` 同时包含 `ovpn/regions/` 地区汇总配置与 `ovpn/nodes/` 单节点配置。只有认证材料完全相同的节点才合并 remote；不同证书的节点分开输出。
### 本次 ZIP 实际生成的地区配置
- `ovpn/regions/Australia.ovpn`：Australia，1 个节点，认证配置分组 1 组。
- `ovpn/regions/Germany.ovpn`：Germany，1 个节点，认证配置分组 1 组。
- `ovpn/regions/Japan-01.ovpn`：Japan，47 个节点，认证配置分组 2 组。
- `ovpn/regions/Japan-02.ovpn`：Japan，3 个节点，认证配置分组 2 组。
- `ovpn/regions/Korea Republic of.ovpn`：Korea Republic of，32 个节点，认证配置分组 1 组。
- `ovpn/regions/Mexico.ovpn`：Mexico，1 个节点，认证配置分组 1 组。
- `ovpn/regions/Netherlands.ovpn`：Netherlands，1 个节点，认证配置分组 1 组。
- `ovpn/regions/Philippines.ovpn`：Philippines，1 个节点，认证配置分组 1 组。
- `ovpn/regions/Russian Federation.ovpn`：Russian Federation，1 个节点，认证配置分组 1 组。
- `ovpn/regions/Taiwan.ovpn`：Taiwan，1 个节点，认证配置分组 1 组。
- `ovpn/regions/Thailand-01.ovpn`：Thailand，1 个节点，认证配置分组 2 组。
- `ovpn/regions/Thailand-02.ovpn`：Thailand，3 个节点，认证配置分组 2 组。
- `ovpn/regions/United Kingdom.ovpn`：United Kingdom，1 个节点，认证配置分组 1 组。
- `ovpn/regions/United States.ovpn`：United States，1 个节点，认证配置分组 1 组。
- `ovpn/regions/Viet Nam.ovpn`：Viet Nam，2 个节点，认证配置分组 1 组。

MAFLYA · https://www.maflya.com · Telegram @flymaf
