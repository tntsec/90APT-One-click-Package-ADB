# 90APT 一键包 ADB（v5.2）


第三代哈弗H6 2021-2024款

一代哈弗大狗 2021-2024款

H6经典版 2024-2025款

坦克300 2021-2024款

12.3英寸中控屏📺︎，华阳100A、安波福403A车机

![](1.jpg)
![防骗提醒哈弗益达冒充王忘杰骗钱](防骗提醒哈弗益达冒充王忘杰骗钱.jpg)


面向 Windows 的**笔记本一键部署车机调试模式无线 ADB** 工具：利用 Windows 移动热点 + 本地 `hosts` 解析 + 本地 HTTPS 服务，模拟车机在线更新接口，向车机下发本地调试包，省去手动搭建 Web 环境的步骤。

![platform](https://img.shields.io/badge/platform-Windows%2010%2F11%20x64-0078D4)
![version](https://img.shields.io/badge/version-v5.2-5B5BD6)
![python](https://img.shields.io/badge/Python-3.12-3776AB)
![license](https://img.shields.io/badge/license-GPL--3.0-blue)

> **免责声明**
> 本项目及工具**完全免费，仅供学习、研究与车机原理测试使用**，任何个人和组织不得用于出售或任何商业用途；下载后请于 24 小时内删除。使用本工具即表示你已阅读并同意程序启动时展示的完整版权声明，因使用本工具产生的任何问题、损失或数据错误由使用者自行承担。若你的车机出现任何问题，请前往 4S 店处理。
>
> 详细教程：<http://gwm.90apt.com/>

---

## 工作原理

```
车机「智能手册」更新请求
        │  (连接到笔记本热点，网关 192.168.137.1)
        ▼
Windows hosts：192.168.137.1 dzsms.gwm.com.cn
        ▼
本机 nginx（80 / 443，自签证书）
  ├─ POST/GET /apiv2/car_apk_update  → 返回伪更新 JSON（apk_version=99999，强制更新）
  └─ GET      /3.0.apk               → 下发 html/3.0.apk（由所选软件包复制而来）
        ▼
车机安装「调试模式 / 德赛西威ADB」调试包 → 开启无线 ADB 调试
```

## 功能特性

- **Fluent 11 柔光玻璃界面**：单窗口 App Shell，左侧参数卡片 + 右侧运行状态与日志，支持高 DPI 缩放。
- **两个软件一键切换**：`调试模式`、`德赛西威ADB`，默认选中 `调试模式`，切换后自动匹配源 APK 并同步为 `html/3.0.apk`。
- **一键启动 / 一键关闭**：自动完成「同步 APK → 写入 hosts → 启动 nginx」；关闭时移除 hosts 记录并结束 nginx。
- **真实状态探测**：实时回读 `hosts` 文件、检查 `html/3.0.apk` 与 nginx 进程、检测 Windows 防火墙状态。
- **防火墙快捷开关**：可在程序内一键关闭 / 开启 Windows 防火墙（全部配置文件）。
- **完整的校验与回滚**：
  - 启动时自动 UAC 提权，提权被取消或失败会弹窗「启动失败」并退出；
  - 启动时检测是否在压缩包临时目录内直接运行，命中则弹窗「禁止在压缩包内运行」；
  - 写入 hosts 后回读校验，未生效会弹窗提示可能被杀毒软件拦截；
  - nginx 启动失败自动回滚 hosts。
- **版权声明弹窗**：启动后展示完整声明，倒计时 10 秒后才可选择「同意」或「拒绝」。
- **运行日志与状态栏**：界面内记录每一步操作，状态栏显示当前阶段与结果。

## 目录结构

```
90APT笔记本一键包ADB/
├─ 一键启动.exe          # 主程序（PyInstaller 单文件打包，Windows x64）
├─ 一键启动.spec         # PyInstaller 打包配置（含图标与 icon.ico 数据）
├─ 90apttools.py         # 主程序源码（Tkinter GUI）
├─ icon.ico              # 自绘 SUV 程序图标（多尺寸）
├─ nginx.exe             # 本地 Web 服务（Windows 版 nginx）
├─ conf/
│  ├─ nginx.conf         # 80 / 443 站点配置与 /apiv2/car_apk_update 模拟接口
│  ├─ cert.pem / key.pem # HTTPS 证书与私钥（请替换为自己的自签证书）
│  ├─ mime.types 等
├─ html/
│  ├─ index.html         # 本地健康检查页
│  ├─ 调试模式.apk        # 「调试模式」对应的调试包
│  ├─ 德赛西威无线ADB.apk # 「德赛西威ADB」对应的调试包（也兼容命名为 德赛西威ADB.apk）
│  └─ 3.0.apk            # 运行时生成的当前下发文件
├─ logs/                 # nginx 日志与 pid（运行时产生）
├─ temp/                 # nginx 临时目录
├─ contrib/              # nginx 自带辅助脚本与语法文件
├─ LICENSE               # GPL-3.0
└─ README.md
```

## 环境要求

- **系统**：Windows 10 / 11 x64
- **权限**：需要管理员权限（用于写入 `hosts`、切换防火墙、监听 80/443）
- **网络**：笔记本需支持并手动开启 **Windows 移动热点**（默认网段 `192.168.137.1`）；车机连接到该热点
- **运行 exe**：无需安装 Python
- **从源码运行**：Python 3.12（标准库 Tkinter 即可；打包需 `pip install pyinstaller`）

## 使用方法

1. 将压缩包**完整解压到普通文件夹**后再运行（请勿在压缩包内直接双击 `一键启动.exe`，程序会检测并阻止）。
2. 双击 `一键启动.exe`，在 UAC 弹窗中选择「是」授予管理员权限。
3. 阅读启动后的**版权声明**，等待 10 秒倒计时结束后点击「同意」进入主界面；点击「拒绝」将退出程序。
4. 手动开启 Windows 移动热点，并让车机连接该热点。
5. 在左侧「选择软件」中确认要下发的调试包（默认 `调试模式`，也可切换为 `德赛西威ADB`）。
6. 点击 **一键启动**，程序会依次同步 APK、写入 hosts、启动 nginx。
7. 在车机上打开「智能手册」，触发数据更新；车机会从本机获取并安装调试包。
8. 使用完成后点击 **一键关闭**，程序会移除 hosts 记录并停止 nginx。

> 若热点通信被防火墙拦截，可点击「关闭防火墙」；使用完毕后建议重新开启。

### 快捷键

| 按键 | 功能 |
|---|---|
| `Ctrl + Enter` | 一键启动 |
| `Esc` | 一键关闭 |

## 运行时检测说明

| 检测项 | 时机 | 行为 |
|---|---|---|
| 压缩包内运行检测 | 程序启动（先于 UAC 与版权声明） | 检测到位于压缩软件临时解压目录（`Rar$`、`7z*`、`BandiZip`、`360zip`、`HaoZip`、`Temp1_*.zip` 等）时弹窗「禁止在压缩包内运行」并退出 |
| 管理员权限 / UAC 提权 | 程序启动 | 自动请求 UAC 提权；被取消或失败时弹窗「启动失败」并退出 |
| 管理员权限兜底 | 点击一键启动 | 无管理员权限时弹窗「权限不足」并中止 |
| hosts 写入校验 | 点击一键启动 | 写入后立即回读 hosts，校验失败弹窗提示可能被杀毒软件拦截 |
| nginx 启动回滚 | 点击一键启动 | nginx 进程异常退出时自动移除 hosts 并提示检查 80/443 占用 |

## 自定义与替换

- **替换调试包**：直接替换 `html/调试模式.apk`、`html/德赛西威无线ADB.apk`（或命名为 `html/德赛西威ADB.apk`）即可；程序会按候选名回退匹配源文件，并复制为 `html/3.0.apk`。
- **修改模拟更新信息**：编辑 `conf/nginx.conf` 中 `/apiv2/car_apk_update` 返回的 JSON（如 `apk_version`、`apk_msg`、`notice`）。
- **替换 HTTPS 证书**：`conf/cert.pem` 与 `conf/key.pem` 仅用于本地 443 服务，建议生成自己的自签证书，不要提交真实 CA 证书的私钥：

  ```bash
  openssl req -x509 -newkey rsa:2048 -nodes -days 3650 \
    -keyout conf/key.pem -out conf/cert.pem \
    -subj "/CN=dzsms.gwm.com.cn" \
    -addext "subjectAltName=DNS:dzsms.gwm.com.cn"
  ```

- **修改 hosts 目标**：`90apttools.py` 中的 `TARGET_ENTRY` / `HOSTS_PATH`；修改后需同步 `conf/nginx.conf` 的 `server_name`、`html/index.html` 中的下载地址。

## 从源码运行与打包

```bash
# 直接运行源码
python 90apttools.py

# 重新打包单文件 exe（产物在 dist/一键启动.exe）
python -m PyInstaller --noconfirm 一键启动.spec
```

打包后将 `dist/一键启动.exe` 复制到项目根目录覆盖旧文件即可。打包与运行时请勿把 `build/`、`__pycache__/`、`logs/*.log`、`temp/` 一起提交到仓库。

## 常见问题

- **提示“未找到 nginx.exe / html 目录”**：请确认已完整解压整个文件夹，而不是只拖出 exe 运行。
- **车机没有弹出更新**：确认车机已连接笔记本热点（网关应为 `192.168.137.1`）、防火墙未拦截、程序状态为「运行中」，再在车机「智能手册」中重新触发更新。
- **hosts 写入失败**：检查安全软件是否拦截了 hosts 修改，或以管理员身份重新运行程序。
- **80 / 443 端口被占用**：关闭占用端口的程序（或之前残留的 nginx 进程）后重试。

## 第三方组件与声明

- `nginx.exe` 及其配置文件来自 nginx 官方发行包，遵循 nginx 自身许可协议。
- `html/` 内的 APK 仅用于本地调试模式部署测试，相关权利归原开发者/权利人所有。
- `调试模式.apk` 与 `德赛西威ADB.apk` 使用公开的 Android 测试签名（AOSP testkey），仅用于调试研究场景。

## 开源协议

本项目源码与文档采用 [GPL-3.0](LICENSE) 协议开源。使用、分发或修改本项目请遵守 GPL-3.0 及上述免责声明。
