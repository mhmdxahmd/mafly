# MAFLYA S5 6.7.0

## 自动节点文件
- `HTTPandSocks5-live.txt`：最近测速通过的 HTTP/HTTPS 与 SOCKS5 节点
- `http.txt`：HTTP/HTTPS 节点
- `socks5.txt`：SOCKS5 节点
- `httpsocks5node.yaml`：Mihomo HTTP/SOCKS5 配置
- `VPNGate.txt`：VPNGate API / CSV 获取到的 OpenVPN 节点清单
- `all-nodes-generated.yaml`：VPNGate OpenVPN Mihomo 配置
- `VPNGate-All.ovpn`：合并 remote 的单配置示例（沿用首个节点认证材料）
- `VPNGate.ovpn.zip`：独立节点配置与合并版配置 ZIP

## Cloudflare TCP Relay
Cloudflare IP 池支持多个 TXT/CIDR/IPv6 来源、并行抓取、去重、TLS 测速、最快或轮询选路；cf-relay.js 通过自定义 HTTPS Agent 使用选中 IP，并保留 Worker 域名 SNI。

## 来源与更新
第三方反代、VPNGate 与 Cloudflare IP 池均支持多个 HTTP(S) 来源。每个来源可单独启用、停用、刷新或删除；重复节点会去重。来源刷新失败或返回空数据时保留该来源上次成功数据。自动任务每 6 小时刷新、测速并更新节点文件。

## 注意
VPNGate 文件仅表示节点配置已获取，不代表节点真实连接成功。Katabump 环境缺少 OpenVPN/TUN 权限时不能作为服务器端真实 VPN 出口使用。`VPNGate-All.ovpn` 适用于共享同一套证书/密钥的节点集合；认证材料不同的节点请使用 ZIP 中各自独立的 `.ovpn`。

关注 Telegram：@flymaf
https://www.maflya.com
