# MAFLYA HTTP / SOCKS5 / VPNGate 节点资源库

欢迎使用 **MAFLYA 节点资源库**。

本目录提供 HTTP、HTTPS、SOCKS5 代理节点，以及 VPNGate OpenVPN 节点配置。提供 TXT、YAML 和 OVPN 等格式，方便不同客户端和设备使用。

**资源目录：** `MAfly1/HTTPandSocks5-live`

**项目地址：** https://github.com/mhmdxahmd/mafly/tree/main/MAfly1/HTTPandSocks5-live

---

## 一、文件列表

| 文件 | 格式 | 说明 |
|---|---|---|
| [HTTPandSocks5-live.txt](./HTTPandSocks5-live.txt) | TXT | HTTP、HTTPS、SOCKS5 综合节点列表 |
| [http.txt](./http.txt) | TXT | HTTP / HTTPS 代理节点列表 |
| [socks5.txt](./socks5.txt) | TXT | SOCKS5 代理节点列表 |
| [httpsocks5node.yaml](./httpsocks5node.yaml) | YAML | HTTP / HTTPS 与 SOCKS5 分类配置，适用于支持相应代理格式的客户端 |
| [VPNGate.txt](./VPNGate.txt) | TXT | VPNGate 原始节点数据 |
| [all-nodes-generated.yaml](./all-nodes-generated.yaml) | YAML | VPNGate 节点生成的 YAML 配置，供支持 OpenVPN 节点的 Mihomo / FLClash 等客户端使用 |
| [VPNGate.ovpn.zip](./VPNGate.ovpn.zip) | ZIP | VPNGate OpenVPN 配置文件合集，解压后可按节点选择 `.ovpn` 文件 |

---

## 二、各文件详细说明

### 1. HTTPandSocks5-live.txt

HTTP、HTTPS 和 SOCKS5 综合节点列表。

适合需要一次获取多种代理协议节点的用户。

### 2. http.txt

只包含 HTTP / HTTPS 代理节点。

可以用于支持 HTTP 或 HTTPS 代理协议的软件和工具。

### 3. socks5.txt

只包含 SOCKS5 代理节点。

可以用于支持 SOCKS5 协议的客户端。

### 4. httpsocks5node.yaml

HTTP / HTTPS 和 SOCKS5 分类 YAML 配置。

- 按协议分类展示节点。
- HTTP / HTTPS 与 SOCKS5 分开管理。
- 定时重新测速并生成可用节点。
- 前三个节点名称用于 MAFLYA 宣传展示，实际服务器地址、端口和协议配置保持原样。

前三个节点名称：

1. 2元/月机场 https://fo.maflya.com
2. 关注TG: @flymaf
3. https://www.maflya.com

### 5. VPNGate.txt

VPNGate 节点原始数据文件。

用于保存获取到的 VPNGate 节点信息，方便查看和进一步处理。

### 6. all-nodes-generated.yaml

VPNGate 节点生成的 YAML 配置。

适用于支持 OpenVPN 类型节点的客户端。实际支持情况取决于客户端版本及其 OpenVPN 配置兼容性。

### 7. VPNGate.ovpn.zip

VPNGate 独立 OpenVPN 配置文件合集。

使用方法：

1. 下载 ZIP 文件。
2. 解压文件。
3. 选择需要使用的国家或地区节点。
4. 将对应 `.ovpn` 文件导入 OpenVPN Connect 或其他兼容 OpenVPN 的客户端。
5. 连接使用。

独立 `.ovpn` 配置可以分别使用各节点自己的认证和证书参数，建议优先使用这种方式。

---

## 三、自动更新机制

HTTP / HTTPS / SOCKS5 代理资源采用定时更新机制：

- 每 6 小时执行一次节点测速与更新。
- 根据测速结果筛选可用节点。
- 重新生成 TXT 和 YAML 文件。
- 更新后的文件可通过本目录直接获取。

VPNGate 节点则通过 VPNGate 数据源获取并生成对应的 TXT、YAML 和 OVPN 配置。

请注意：节点的可用性、延迟和连接速度会随时间变化。文件中存在的节点不代表任何时间都能保证连接成功。

---

## 四、使用注意事项

1. 代理节点属于公开网络资源，请勿用于违法活动。
2. 免费节点可能随时失效、变更或停止服务。
3. 不建议使用公开代理处理银行、支付、密码等敏感信息。
4. OpenVPN 节点需要使用兼容 OpenVPN 的客户端。
5. 不同客户端对 YAML 配置和 OpenVPN 参数的支持可能不同。
6. 如果某个节点连接失败，可以尝试其他节点。

---

## 五、MAFLYA 官方入口

- **官方网站：** https://www.maflya.com
- **Telegram 频道：** https://t.me/flymaf
- **机场服务：** https://fo.maflya.com

关注 Telegram 频道，获取资源更新及相关公告。

---

**MAFLYA — Proxy Resources & OpenVPN Nodes**

资源仅供学习、测试和技术交流使用。readme
