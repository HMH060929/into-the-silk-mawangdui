from pathlib import Path
import json,zipfile,hashlib
root=Path.cwd();site=next(p for p in root.iterdir() if p.is_dir() and (p/'index.html').exists())
new=['css/three-realms.css','css/decode-gallery.css','css/exhibition-polish.css']
changed=['index.html']+[p.relative_to(site).as_posix() for p in sorted(site.glob('html/**/*.html'))]
report=f'''《一帛入梦》改版交付说明
完成日期：2026年11月28日

一、交付与运行
实际源码目录：{site}
直接用浏览器打开该目录的 index.html 即可，无安装、无构建步骤。
也可在源码目录使用 Python 本地预览：python -m http.server 8000 --bind 127.0.0.1
随后访问 http://127.0.0.1:8000 。测试期间使用本机 8766 端口，交付前会停止临时测试服务。
最终压缩包：一帛入梦-改版完成.zip。解压后打开 一帛入梦/index.html。
备份：{root / '原版完整备份-20261128.zip'}
备份包含修改前完整源码、__MACOSX 元数据和两个参考 MP4，已验证 ZIP 校验完整。
恢复：解压备份到新文件夹即可得到原版；确认后自行替换工作目录。
原源码目录名称沿用既有名称，没有重命名、移动原素材。

二、视频分析范围
视频1《一帛入梦｜27》时长84.22秒，视频2《汉梦 · 马王堆｜27号》时长40.84秒。
各按完整时长等间隔抽取20张关键帧，并额外提取视频2约24、27、33.5、35秒画面的清晰局部。关键帧保存在“交付检查/关键帧”。这属于关键帧分析，并非逐帧观看或音轨分析。
视频1核对了开场山水、线描显色、五境转盘、完整帛画、解码和颜色修复。
视频2借鉴了约24秒的横向主图与邻图露出、33.5秒的暗背景大标题与底部进度，未引入其饮食、音乐、服饰专题、图鉴或图片墙。
两个参考视频仅存在根目录和原版备份，均不进入部署包。音乐仍使用原站 silk-loop.m4a。

三、两项核心结构
1. 一画三界：插入帛画显现之后、五境之前。三个连续 article 按天界→人间→地下排列，继续滚动直接进入原五境。复用完整T形帛画做不同位置的暗化模糊背景，前景分别是日月与神祇、华盖与辛追人群、横板与巨人双鱼。大标题、英文辅助层级、说明、主体、背景分层。支持滚动动画时采用 sticky 与 view-timeline，前景逐渐显现，当前阶段进度线随 contain 范围增长；已读阶段静态填满。无时间线或减少动态效果时，各阶段保留正常文档流和完整可读内容。
2. 解码入口：保留五个问题、原顺序、卡片锚点和原详情链接。入口改为横向 flex 列表、原生 overflow-x 和 scroll-snap-align:center。屏幕两侧露出相邻卡片；支持时间线时根据 inline view timeline 改变缩放、明暗与层级。底部横向进度线关联实际 scroll timeline。支持手指滑动、触控板/横向滚轮、键盘方向键、五个文字定位入口及点击进入详情，不包含拖拽脚本或轮播定时器。

四、全站优化
保留原山水开场、显色过程、五境圆台、每境观画/细读/修复、完整帛画、五个问题正文和所有素材。
新增共享视觉样式，统一44px左右的主要点击区域、键盘Focus、轻微Hover放大、触摸反馈和固定导航底色。
目录采用原生 details，显示紧凑章节菜单；点击“目录”可展开与收起。
音乐入口采用原生 details 展开真实 audio controls，替代原来放大且透明的控件覆盖方式。
五境与解码详情补统一站名和顶部底色，避免正文透过顶栏干扰阅读。
修正长页面跨页hash定位，补齐五境转盘及序章文字在无滚动时间线/减少动态效果时的可读布局。
首页保留原媒体、拼图解锁/归位/重置，修复功能仍由原生表单和CSS状态驱动。

五、新增文件
'''+ '\n'.join(new)+'''

六、修改文件
'''+ '\n'.join(changed)+'''

原有21个CSS文件保留不动，通过最后加载的3个CSS文件增量覆盖。
原有全部阅读段落、标题、图注、题目已与备份对照，未发现丢失。素材文件逐字节比较一致。
“交付检查”内的Python脚本、JSON、截图和视频帧属于验证资料，不是网页资源，不进入网站部署包。

七、测试结果
使用本机Chrome无头浏览器，网页脚本禁用，实际HTTP运行检查。
1440×900：11页无整页横向溢出，无图片加载失败；5张卡片居中位置720px。
768×1024：11页无整页横向溢出，无图片加载失败；5张卡片居中误差小于0.5px。
390×844：11页无整页横向溢出，无图片加载失败；5张卡片居中位置195px。
手机检查包含触摸事件模拟；不是实体手机硬件验收。
24项交互检查通过：章节目录、音乐控件入口、5组卡片进入/返回、原生触摸滑动、完整拼图与重置、5境修复完成与重置、错误试色撤回/重试、5境转盘显示、桌面横向滚轮、键盘横向滚动、减少动态效果与无滚动时间线降级。
静态检查：11个HTML、24个CSS、56张WebP；无缺失资源/锚点、重复id、脚本标签、内联事件或内联CSS。成品不含JS/框架/MP4/非WebP位图；原SVG保持SVG，字体和原音频保留。
网络请求检查没有400/500响应，没有浏览器页面错误。
完整帛画、问题解读、图像细读、颜色修复均保留。静态、保存性、响应式、交互及进度检测JSON在交付检查目录。
最终截图以文件名包含final或completed的WebP为准；较早截图仅记录检查过程。

八、兼容边界与未验证项
没有发现阻断浏览的遗留问题。未做实体iOS Safari、Android和Firefox浏览器实机验证；不能把Chrome模拟尺寸视作全部平台验收。
不支持滚动驱动动画时，三界和五境以可读静态章节显示；横向Scroll Snap仍可用，但自动中心明暗缩放和连续进度退化为静态提示。测试通过替换CSS特性查询模拟该分支，没有冒充旧版浏览器实测。
原站拼图与修复依赖现代CSS :has，读图弹层依赖原生HTML popover；非常旧的浏览器不保证这些原交互。
无JavaScript意味着没有鼠标按住拖拽轮播、定时轮播、跨页面音频连续播放、跨页/刷新进度存储。目录通过再次点击“目录”收起；不会通过脚本在点选章节后自动关闭。
音乐需用户在原生播放器里主动播放；不同浏览器的原生播放器外观不同。

九、复核记录
static-check.json：资源引用与技术合规
preservation-results.json：备份完整性、内容和原素材保留
browser-results.json：33个页面/尺寸组合、5卡片定位
interaction-results.json：24项交互检查
final-layout-results.json：最终解码整屏布局
progress-results.json：两种底部进度与滚动的对应
截图/：桌面、平板、手机截图
关键帧/：参考视频关键帧
验证脚本仅用于开发检查，运行前需本地安装Pillow、imageio-ffmpeg、Playwright；它们不是网站依赖。
'''
(root/'交付说明.txt').write_text(report,'utf-8')
manifest={'new':new,'modified':changed,'unchanged_original_css':21}
(root/'交付检查/文件变更清单.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),'utf-8')
with zipfile.ZipFile(root/'一帛入梦-改版完成.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in site.rglob('*'):
  if p.is_file() and p.name!='.DS_Store':z.write(p,'一帛入梦/'+p.relative_to(site).as_posix())
 z.write(root/'交付说明.txt','交付说明.txt')
with zipfile.ZipFile(root/'一帛入梦-改版完成.zip') as z:
 assert z.testzip() is None
 assert not any(Path(p).suffix.lower() in ['.js','.mp4','.png','.jpg','.jpeg'] for p in z.namelist())
print('Packaged', (root/'一帛入梦-改版完成.zip').stat().st_size, 'bytes')
