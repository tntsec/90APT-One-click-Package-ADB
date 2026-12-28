# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个"90APT笔记本一键部署调试模式无线ADB"工具，用于在Windows笔记本电脑上快速部署车机调试环境。主要功能是通过无线ADB连接对车载信息娱乐系统进行调试。

## 架构

```
├── 90apttools.py     # 主程序 - Tkinter GUI应用
├── nginx.exe         # Web服务器 - 提供APK下载和API服务
├── conf/
│   ├── nginx.conf    # Nginx配置 - HTTPS服务器和API端点
│   ├── cert.pem      # SSL证书
│   └── key.pem       # SSL私钥
└── html/
    ├── index.html    # 健康检查页面
    ├── 安波福.apk     # 安波福车机APK
    ├── 华阳.apk       # 华阳车机APK
    └── 3.0.apk       # 运行时使用的APK（由程序根据选择复制）
```

## 核心功能流程

1. **启动服务** (`start_all` 方法):
   - 根据选择的类型（安波福/华阳）复制对应APK到 `html/3.0.apk`
   - 添加hosts解析: `192.168.137.1 dzsms.gwm.com.cn`
   - 启动nginx服务

2. **停止服务** (`stop_all` 方法):
   - 移除hosts解析记录
   - 停止nginx进程

3. **nginx API端点** (`/apiv2/car_apk_update`):
   - 返回JSON响应，包含APK版本信息和下载URL
   - APK下载URL: `https://dzsms.gwm.com.cn/3.0.apk`

## 运行要求

- 需要管理员权限运行（用于修改hosts文件和防火墙设置）
- 需要Windows热点已开启
- 车机需要连接到笔记本热点

## 技术栈

- Python 3 + Tkinter (GUI)
- nginx (Web服务器)
- 自签名SSL证书 (HTTPS 443端口)

## 打包命令

使用 PyInstaller 打包为单文件 exe：
```bash
python -m PyInstaller --onefile --windowed --name "一键启动" 90apttools.py
```

打包产物输出到 `dist/` 目录，需要手动复制到主目录替换原文件。