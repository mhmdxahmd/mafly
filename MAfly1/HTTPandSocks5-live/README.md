# MAFLYA HTTP / SOCKS5 / VPNGate / Cloudflare 节点资源库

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
| `httpsocks5node.yaml` | 可直接导入 Mihomo / Clash Meta 的 HTTP、HTTPS 与 SOCKS5 配置。 |
| `VPNGate.txt` | VPNGate 获取到的 OpenVPN 节点原始清单；获取不代表连接测试通过。 |
| `VPNGate-All.ovpn` | 合并 remote 的单个 OpenVPN 配置示例；沿用首个节点的证书和密钥。 |
| `all-nodes-generated.yaml` | VPNGate OpenVPN 节点的 Mihomo YAML 配置。 |
| `VPNGate.ovpn.zip` | 按国家目录保存每个节点独立的 .ovpn 文件，并附 README.txt 与合并版（如可生成）。 |

## 文件使用方法

- **TXT 节点文件**：使用支持对应协议的客户端导入或复制节点。`http.txt` 只含 HTTP/HTTPS，`socks5.txt` 只含 SOCKS5，`HTTPandSocks5-live.txt` 为合并列表。节点 URI 保留协议及源节点认证信息。
- **Mihomo YAML**：将 `httpsocks5node.yaml` 或 `all-nodes-generated.yaml` 导入 Mihomo / Clash Meta；导入前请检查客户端对相应协议字段的支持。
- **OpenVPN 单节点配置**：解压 `VPNGate.ovpn.zip`，按国家目录选择独立 `.ovpn` 文件，再导入 OpenVPN Connect 或 OpenVPN GUI。每个独立文件保留该节点原始证书、密钥和连接参数。
- **VPNGate-All.ovpn**：这是合并 remote 的示例文件，沿用首个节点的认证材料；不同节点证书/密钥不一致时，不要用它代替 ZIP 中的独立配置。
- **Cloudflare CSV / 报告**：`results.csv` 可用 Excel 打开；报告记录首轮与复测数据，排名只按两轮平均下载速度。

## 第三方 HTTP / SOCKS5 广告标记
可用节点列表中，三条广告标记分别放在每种协议前三个真实节点之前；它们是注释行，不是代理节点。不会替换节点地址、端口、认证信息、标签或测速排序。

## Cloudflare IP 优选规则
Cloudflare 优选使用 1 MB 下载测试。每轮均要求 HTTP 200、速度至少 3 Mbps、下载完成率至少 80%；每个地区按首轮速度选前 30 个复测，最终按两轮平均速度排序，每个地区最多保留 30 个。地区代码支持 `IP#HK`、`IP,HK`、`HK,IP`、`IP|HK`、`HK|IP` 等格式。

## 自动更新说明
第三方反代与 Cloudflare IP 来源按配置周期刷新并测速；VPNGate 节点按来源更新并导出。GitHub 文件按任务生成结果更新；空节点文件会跳过，避免用空文件覆盖旧资源。README 仅在手动发布新功能或资源目录发生变化时更新，不随每六小时例行测速反复改写。

## 重要说明
- TXT / YAML / OVPN 文件表示节点信息已获取或配置已生成，不代表节点当前一定可连接；节点可能过期、被运营商阻断或服务端停止。
- Katabump 缺少 OpenVPN、TUN 或 NET_ADMIN 权限时，不能把 VPNGate 节点描述为已在服务器端建立真实 VPN 隧道。
- 服务器端 Cloudflare 优选测速反映 Katabump 出口网络；它不等于每位用户本地运营商的测速结果。用户本地网络测速需要在用户设备上运行本地测试程序，不能由服务器代测。

MAFLYA · https://www.maflya.com · Telegram @flymaf
