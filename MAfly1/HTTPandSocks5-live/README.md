# MAFLYA HTTP / SOCKS5 / Telegram / VPNGate / Cloudflare 节点资源库

欢迎使用 MAFLYA 节点资源库。此 README 用作长期文件目录与使用说明，不作为版本更新日志。

## 官方入口
- 网站导航：https://www.maflya.com
- Telegram 频道：https://t.me/flymaf
- 机场入口：https://fo.maflya.com

## 当前已生成并成功发布的文件

| 文件路径 | 用途与格式 |
|---|---|
| `HTTPandSocks5-live.txt` | HTTP/HTTPS 与 SOCKS5 合并可用节点，保留协议、认证信息和节点备注。 |
| `http.txt` | 仅包含最近测速通过的 HTTP/HTTPS 代理节点。 |
| `socks5.txt` | 仅包含最近测速通过的 SOCKS5 代理节点。 |
| `httpsocks5node.yaml` | 可直接导入 Mihomo / Clash Meta 的 HTTP、HTTPS 与 SOCKS5 配置；YAML 来源节点尽量保留 TLS、SNI、认证和其他兼容参数。 |
| `yamltohttpsocks5.txt` | 将已启用 YAML 来源中的 HTTP、HTTPS、SOCKS5、SOCKS5H 节点转换为 URI；其他协议明确跳过。 |
| `tgthirdproxy.txt` | Telegram 内置 SOCKS5 专用导入清单。每个通过最近测速的 SOCKS5 节点生成 https://t.me/socks 与 tg://socks 两种一键连接链接；HTTP/HTTPS 节点不伪装转换。 |
| `cf-local-optimizer.py` | Windows 本地网络测速程序；在用户自己的电脑上绑定候选 IP、保留 HTTPS SNI 并生成本地 TXT / 报告 / CSV。 |
| `VPNGate.txt` | VPNGate 获取到的 OpenVPN 节点原始清单；获取不代表连接测试通过。 |
| `VPNGate-All.ovpn` | 合并 remote 的单个 OpenVPN 配置示例；沿用首个节点的证书和密钥。 |
| `all-nodes-generated.yaml` | VPNGate OpenVPN 节点的 Mihomo YAML 配置。 |
| `VPNGate.ovpn.zip` | 同时包含 ovpn/regions/ 地区汇总 OVPN 与 ovpn/nodes/ 每节点独立 OVPN；地区汇总仅合并认证材料一致的节点。 |

## 文件使用方法

- **TXT 节点文件**：使用支持对应协议的客户端导入或复制节点。`http.txt` 只含 HTTP/HTTPS，`socks5.txt` 只含 SOCKS5，`HTTPandSocks5-live.txt` 为合并列表。节点 URI 保留协议及源节点认证信息。
- **Telegram 内置代理**：下载 `tgthirdproxy.txt`，或在网站 / TG 机器人发送 `/tgthird`。文件为每个最近测速通过的 SOCKS5 节点生成 `https://t.me/socks` 和 `tg://socks` 两种导入链接，包含 server、port、user、pass；点击后由 Telegram 自己连接并执行延迟测试。Telegram 原生 SOCKS5 导入不接受 HTTP/HTTPS 节点，故这些节点会统计但不会转换。MTProto 的 `t.me/proxy` 需要独立 secret，本项目的普通 HTTP/SOCKS5 节点不能生成 MTProto 链接。
- **Mihomo YAML**：将 `httpsocks5node.yaml` 或 `all-nodes-generated.yaml` 导入 Mihomo / Clash Meta；导入前请检查客户端对相应协议字段的支持。
- **OpenVPN 地区配置**：解压 `VPNGate.ovpn.zip`，优先从 `ovpn/regions/` 选择地区汇总 `.ovpn`；如该地区有多个认证分组则分别尝试。`ovpn/nodes/` 保存每个节点独立的原始配置，可导入 OpenVPN Connect 或 OpenVPN GUI。
- **VPNGate-All.ovpn**：这是合并 remote 的示例文件，沿用首个节点的认证材料；不同节点证书/密钥不一致时，不要用它代替 ZIP 中的独立配置。
- **Cloudflare CSV / 报告**：`results.csv` 可用 Excel 打开；报告记录首轮与复测数据，排名只按两轮平均下载速度。

## 第三方 HTTP / SOCKS5 广告入口
YAML 文件最前面列出三条宣传入口说明。它们不是代理服务器节点；真实代理节点从 proxies 列表开始。由于宣传网址没有提供代理服务器地址、端口和认证参数，不能伪造成可连接节点。节点原始地址、端口、认证、测速结果和排序均保持不变。

## Cloudflare IP 优选规则
Cloudflare 优选采用 CFData-WEB 风格的候选 IP 直连 HTTPS 持续下载测试：固定候选 IP，SNI/Host 使用 speed.cloudflare.com，最多采样 10 秒或 200MB；两轮均要求 HTTP 200 且速度至少 3 Mbps。每个地区按首轮速度选前 30 个复测，最终按两轮平均速度排序，每个地区最多保留 30 个。地区代码支持 `IP#HK`、`IP,HK`、`HK,IP`、`IP|HK`、`HK|IP` 等格式。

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
- `ovpn/regions/Croatia (LOCAL Name_ Hrvatska).ovpn`：Croatia (LOCAL Name_ Hrvatska)，3 个节点，认证配置分组 1 组。
- `ovpn/regions/Japan-01.ovpn`：Japan，44 个节点，认证配置分组 2 组。
- `ovpn/regions/Japan-02.ovpn`：Japan，3 个节点，认证配置分组 2 组。
- `ovpn/regions/Korea Republic of-01.ovpn`：Korea Republic of，30 个节点，认证配置分组 2 组。
- `ovpn/regions/Korea Republic of-02.ovpn`：Korea Republic of，1 个节点，认证配置分组 2 组。
- `ovpn/regions/Peru.ovpn`：Peru，1 个节点，认证配置分组 1 组。
- `ovpn/regions/Russian Federation-01.ovpn`：Russian Federation，6 个节点，认证配置分组 2 组。
- `ovpn/regions/Russian Federation-02.ovpn`：Russian Federation，6 个节点，认证配置分组 2 组。
- `ovpn/regions/Saudi Arabia.ovpn`：Saudi Arabia，1 个节点，认证配置分组 1 组。
- `ovpn/regions/United States-01.ovpn`：United States，1 个节点，认证配置分组 2 组。
- `ovpn/regions/United States-02.ovpn`：United States，1 个节点，认证配置分组 2 组。
- `ovpn/regions/Viet Nam.ovpn`：Viet Nam，1 个节点，认证配置分组 1 组。

MAFLYA · https://www.maflya.com · Telegram @flymaf
