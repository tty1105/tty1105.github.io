# 照片自动水印

将自己拍摄、准备展示的照片上传到本目录（支持 JPG、JPEG、PNG、WebP）。
提交到 master 后，GitHub Actions 会在 images/photos/ 中生成同名的带水印图片，
随后自动更新网站。通常需要等待几分钟；可在 Actions → Watermark photos 查看状态。

例如上传本目录的 conference-2026.jpg 后，在 _pages/about.md 或其他页面中添加：

```markdown
![会议照片](/images/photos/conference-2026.jpg)
```

如有子目录，输出会保留相同目录结构。建议使用简单的英文文件名，避免空格。
此流程只生成图片；照片的位置、顺序和说明由页面中的 Markdown 决定。

## 调整水印

编辑 watermark.json 即可修改全部照片的水印：

- text：默认 © Tianyu Tu，位于右下角。
- opacity：透明度，默认 0.6（0 到 1 之间，越大越明显）。
- font_size_ratio：字号相对于照片短边的比例，默认 0.03。
- margin_ratio：距离边缘的比例，默认 0.025。
- max_text_width_ratio：水印最大宽度占照片宽度的比例，默认 0.45。

更换原图或修改配置会从原图重新生成，不会重复叠加水印。
删除原图后，对应的生成图片也会删除；请同时移除页面中对应的图片链接。
images/photos/ 由脚本管理，请直接编辑或上传本目录中的原图。
现有头像、科研图和其他 images/ 文件不会被处理。

原图不发布到个人网站，但仍保存在这个公开 GitHub 仓库中，可以被他人访问。
生成图片会校正 EXIF 旋转方向并去除 EXIF 信息；动态图片不在支持范围内。
