# Cloudinary 资产迁移报告

最新清单以 docs/cloudinary-migration/latest-urls.txt 为唯一来源；103 个 URL 均 HTTP 200，文件 SHA256 与本地上传文件一致。未上传、未提交、未推送、未发布。

## 结果

```json
{
  "html_scanned": 12,
  "css_scanned": 50,
  "svg_scanned": 4,
  "image_references_before": 348,
  "latest_urls": 103,
  "validated_urls": 103,
  "http_failures": 0,
  "replaced_references": 348,
  "replaced_reference_formats": {
    "WEBP": 277,
    "GIF": 65,
    "SVG": 6
  },
  "replaced_asset_formats": {
    "WEBP": 70,
    "SVG": 4,
    "GIF": 8
  },
  "gif_priority_assets": 8,
  "ambiguous_gif_alternatives": 13,
  "remaining_local_image_references": 0,
  "remaining_local_images": [],
  "changed_html": [
    "index.html",
    "html/decode/giant-hands.html",
    "html/decode/identify-xinzhui.html",
    "html/decode/sun-bird.html",
    "html/decode/twin-gates.html",
    "html/decode/vessels.html",
    "html/realms/encounter.html",
    "html/realms/gate.html",
    "html/realms/heaven.html",
    "html/realms/human.html",
    "html/realms/underworld.html"
  ],
  "changed_css": [
    "css/decode-gallery.css",
    "css/decode-giant-hands.css",
    "css/decode-jade.css",
    "css/decode-narrative.css",
    "css/decode-scenery.css",
    "css/encounter-atmosphere.css",
    "css/focus-intro.css",
    "css/gate-opening.css",
    "css/heaven-calligraphy.css",
    "css/home.css",
    "css/paper-surface.css",
    "css/prologue-light.css",
    "css/realm-compositions.css",
    "css/realm-entry-surface.css",
    "css/realm-ink-entry.css",
    "css/realm-reference.css",
    "css/silk-reveal.css",
    "css/standalone.css",
    "css/story.css",
    "css/three-realms.css",
    "css/wheel.css"
  ],
  "changed_svg": [],
  "source_backup": "D:\\桌面C\\交互课程\\汉梦\\一帛入梦_本地参考资料与备份\\07_Cloudinary链接迁移\\20261202-020554",
  "third_realm_clouds": "NOT_FOUND: no URL supplied; no such currently referenced asset found",
  "f2_char_urls_distinct": true,
  "website_changes_url_only": true,
  "browser_validation": {
    "checked": 33,
    "brokenImageCases": 0,
    "cdnErrorCases": 0,
    "executionErrors": 0,
    "overflowCases": 0,
    "interactionChecks": 33
  },
  "published": false,
  "reference_scan_including_svg_fragments": 392,
  "svg_internal_fragment_references_preserved": 44,
  "selected_download_bytes": 29344385,
  "gif_download_bytes": 3586667,
  "largest_selected_gif_bytes": 512996,
  "unmatched_scene_gifs": 5,
  "incompatible_canvas_gif_alternatives": 8
}
```

## GIF 优先与保留项

8 张 GIF 的可见像素、画布、透明度、帧数、循环和时序均与现用动画一致，优先使用 GIF。另 8 张来源可追溯，但现用 WebP 经裁切或画布适配；直接使用原 GIF 会改变构图，因此迁移到对应的原样 WebP URL，并列为 AMBIGUOUS 待确认。5 张 UUID 场景 GIF 没有可靠对应记录，未插入静态位置。

第三境的鱼、异兽、巨人三张 GIF 均纳入核对与替换，未遗漏第三张。第二境两个角色素材分别匹配，没有共用一个 URL。third-realm/clouds 没有提供 URL，标记 NOT_FOUND；当前页面未发现此分类的现用素材。

## 文件变更

- index.html
- html/decode/giant-hands.html
- html/decode/identify-xinzhui.html
- html/decode/sun-bird.html
- html/decode/twin-gates.html
- html/decode/vessels.html
- html/realms/encounter.html
- html/realms/gate.html
- html/realms/heaven.html
- html/realms/human.html
- html/realms/underworld.html
- css/decode-gallery.css
- css/decode-giant-hands.css
- css/decode-jade.css
- css/decode-narrative.css
- css/decode-scenery.css
- css/encounter-atmosphere.css
- css/focus-intro.css
- css/gate-opening.css
- css/heaven-calligraphy.css
- css/home.css
- css/paper-surface.css
- css/prologue-light.css
- css/realm-compositions.css
- css/realm-entry-surface.css
- css/realm-ink-entry.css
- css/realm-reference.css
- css/silk-reveal.css
- css/standalone.css
- css/story.css
- css/three-realms.css
- css/wheel.css

## 验证范围

完成 103 个真实 URL 下载、实际格式解码、上传文件 SHA256 比对、GIF 帧时序/透明度/画布比对、原代码仅 URL 子串变更检查。浏览器检查完成：11 个页面 × 1440/768/390 三种宽度，共 33 次；图片加载失败 0、Cloudinary 请求错误 0、执行异常 0、横向溢出 0，33 次基本展开/滚动检查通过。网页只修改 URL，未改尺寸、定位、布局或交互。原始素材全部保留。

## 引用计数说明

实际外部图片引用 348 处已全部迁移。扫描得到的另外 44 处是 SVG 内部 #id 引用，必须保留，不是未迁移图片。

GIF 性能：本轮采用的 GIF 总计 3586667 字节，最大单张 512996 字节；已通过真实 CDN 浏览器加载检查，未进行网络限速性能基准。

5 张 UUID 场景 GIF 已查看首帧与中间帧，但当前没有可靠的一一来源记录，因此不按清单顺序或视觉相似强行替换。
