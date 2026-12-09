# 照片自动水印

将自己拍摄、准备展示的照片上传到本目录（支持 JPG、JPEG、PNG、WebP）。
提交到 master 后，GitHub Actions 会在 images/photos/ 中生成同名的带水印图片，
随后自动更新网站。通常需要等待几分钟；可在 Actions → Watermark photos 查看状态。

上传到本目录的照片生成水印后，会自动出现在导航栏的 Gallary 页面（/gallary/）。
无需手动添加图片链接。默认桌面每行 3 张、平板每行 2 张、手机每行 1 张。
点击照片可以在新标签页查看水印原尺寸图片。

如需在主页或其他页面单独插入照片，例如 conference-2026.jpg，可添加：

```markdown
![会议照片](/images/photos/conference-2026.jpg)
```

如有子目录，输出会保留相同目录结构。建议使用简单的英文文件名，避免空格。
## 分小节、小节说明和图片 caption

编辑 _data/gallery.yml 即可管理整个相册。例如：

```yaml
sections:
  - title: "校园"
    description: |
      这里写校园照片的说明，可写多个句子。
    columns: 3
    photos:
      - image: "/images/photos/NJU1.jpg"
        caption: "这里填写第一张照片的说明"
      - image: "/images/photos/NJU2.jpg"
        caption: "这里填写第二张照片的说明"

  - title: "另一个主题"
    description: "这里写这个小节自己的说明。"
    columns: 2
    photos:
      - image: "/images/photos/NJU3.jpg"
        caption: "这里填写这张照片的说明"
```

小节和照片都按照配置文件中的顺序显示。description 支持 Markdown 和分段；
caption 显示在图片下方。image 的路径和大小写必须与生成图片完全一致，
例如 NJU7.JPG 的扩展名是大写。每个小节的 columns 可单独调整电脑端每行数量。
新上传、尚未分组的照片会自动出现在 More photographs 小节中；
给它在配置中添加分组后，就会自动移到指定小节，不会在 More photographs 中重复出现。
删除图片后，对应的配置项不会继续显示为损坏图片，也可自行删除该配置项。


## 调整水印

编辑 watermark.json 即可修改全部照片的水印：

- text：默认 © Tianyu Tu，位于右下角。
- opacity：透明度，默认 0.6（0 到 1 之间，越大越明显）。
- font_size_ratio：字号相对于照片短边的比例，默认 0.03。
- margin_ratio：距离边缘的比例，默认 0.025。
- max_text_width_ratio：水印最大宽度占照片宽度的比例，默认 0.45。

更换原图或修改配置会从原图重新生成，不会重复叠加水印。
删除原图后，对应的生成图片和 Gallary 展示条目也会自动移除；
如在其他页面手动引用过这张照片，请同时移除对应的图片链接。
images/photos/ 由脚本管理，请直接编辑或上传本目录中的原图。
现有头像、科研图和其他 images/ 文件不会被处理。

原图不发布到个人网站，但仍保存在这个公开 GitHub 仓库中，可以被他人访问。
生成图片会校正 EXIF 旋转方向并去除 EXIF 信息；动态图片不在支持范围内。
