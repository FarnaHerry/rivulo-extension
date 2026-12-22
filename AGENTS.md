# Rivulo Extension

- 修改前检查 `git status`，保留已有改动。未经明确授权，不提交、推送、打标签、发布或提交商店。
- 浏览器代码在 `extension/`，文案同步英文和简体中文。保留 Chromium 离线公钥、商店 ID、Firefox ID 和本机通信协议。桌面端位于 [Rivulo](https://github.com/FarnaHerry/rivulo)。
- 自动接管默认关闭，排除隐私窗口。只有明确选择「用浏览器下载」才交还浏览器。关闭或超时视为取消。嗅探只按需读取当前页，不发送未选中的链接。
- 运行 [README](README.md) 中的测试和打包命令以及 `git diff --check`。只在隔离浏览器配置中测试本机交接。
- 扩展独立发版，按[商店发布指南](docs/extension-stores.md)更新受影响的清单。不要提交构建产物、凭据、个人浏览记录或含令牌的 URL。
