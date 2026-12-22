# <img src="extension/icon128.png" width="40" alt=""> Rivulo Extension

将浏览器下载交给本机 [Rivulo](https://github.com/FarnaHerry/rivulo) 确认。支持 Chrome、Edge、Chromium 和 Firefox，可手动发送链接、按需嗅探当前页资源，或在普通窗口开启自动接管。

[Chrome 应用商店](https://chromewebstore.google.com/detail/ekiigopgflgldpmhahaekgaikohpkmop) · [安装与使用](https://github.com/FarnaHerry/rivulo/blob/main/docs/browser-extension.md) · [隐私说明](https://farnaherry.github.io/rivulo/privacy.html)

在桌面端「浏览器扩展」中选择浏览器，配置本机连接。Chrome 和 Chromium 可用「从商店安装」，离线安装选「快速安装」。请只启用一份扩展。Firefox 离线版需临时加载。

## 本地开发

使用 Node.js 22 和 Python 3.11 或更新版本。从仓库根目录运行以下命令。

```sh
node tests/extension.cjs
python -B tests/extension_release.py
python scripts/package.py
python scripts/package.py --store
```

- `target/extensions/` 包含离线 ZIP 和 SHA256SUMS。开发时可直接在 Chromium 系浏览器加载 `extension/`。
- `target/store/` 包含供商店审核的 ZIP。Chrome 和 Edge 使用 browser 包，已去除开发公钥。Firefox 使用 firefox 包。
- [CI](.github/workflows/extension.yml) 用已发布的 Linux 桌面端和独立 Chrome for Testing 配置验证本机通信。修改协议时需同步验证桌面端兼容性。

## 发布

从 0.1.6 迁入，保留原商店 ID 和 Native Messaging 协议。上一次[离线包](https://github.com/FarnaHerry/rivulo/releases/tag/v0.1.6)随桌面端发布。后续版本见[扩展发行页](https://github.com/FarnaHerry/rivulo-extension/releases)。

更新受影响的清单版本，合入 main 并通过测试后推送 `v<版本>` 标签。标签须匹配两份清单中较高的版本。CI 验证通过后自动发布两份离线 ZIP 和校验清单。商店包留在同次运行的 `store-submissions` 中，按[商店发布指南](docs/extension-stores.md)提交审核。桌面端单独固定兼容的扩展提交。

## 许可证

[MIT](LICENSE) © 2026 FarnaHerry。
