# 视觉资源

主页不需要构建：GitHub 直接展示 `README.md` 和 `assets/*.svg`。

修改插画或卡片文案后，可用 Python 3.10+ 重新生成：

```sh
python -m pip install -r tools/requirements.txt
python tools/render_assets.py
```

生成器首次运行会将固定版本的 Noto Sans SC、Space Grotesk 下载到 `.cache/fonts/`，并保留字体的 OFL 许可到 `assets/`。文字转换为矢量路径，避免 GitHub 图片代理或访问者电脑缺少中文字体时出现方框、错位；每张 SVG 同时保留可读的 `<title>` 和 `<desc>`，README 中也提供替代文本和原生文本链接。

图片为原创矢量插画，不是产品截图。项目介绍来自各仓库公开 README；徽章由 Shields.io 实时读取 GitHub 数据，不在图片内固化 Star 数。
