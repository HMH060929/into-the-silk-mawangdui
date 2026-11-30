from pathlib import Path
import re
root=Path.cwd(); site=next(p for p in root.iterdir() if p.is_dir() and (p/'index.html').exists())
index=site/'index.html'; s=index.read_text('utf-8')
s=s.replace('</head>','  <link rel="stylesheet" href="css/three-realms.css">\n  <link rel="stylesheet" href="css/decode-gallery.css">\n  <link rel="stylesheet" href="css/exhibition-polish.css">\n</head>')
# Native disclosure keeps navigation accessible without scripting.
a=s.index('    <input class="menu-toggle"'); b=s.index('\n  </header>',a)
items=[('prologue','01','序章','入画'),('three-realms','02','一画三界','天 · 人 · 地'),('realms','03','五境','读画'),('silk-puzzle','04','帛画拼图','拼回五境'),('decode','05','帛画解码','换一个问题'),('epilogue','06','尾章','完整帛画')]
s=s[:a]+'''    <details class="chapter-menu">
      <summary class="menu-button">目录</summary>
      <nav class="chapter-dropdown" aria-label="章节目录">
        <ol>\n'''+''.join(f'          <li><a href="#{id}"><span>{n}</span><strong>{title}</strong><small>{note}</small></a></li>\n' for id,n,title,note in items)+'''        </ol>
      </nav>
    </details>'''+s[b:]
s=s.replace('<a href="#realms"><span>五境</span>','<a href="#three-realms"><span>三界</span><i></i></a>\n    <a href="#realms"><span>五境</span>')
s=s.replace('<main>','<a class="skip-link" href="#three-realms">跳到一画三界</a>\n  <main id="main-content">',1)
stages=[('sky','天界','日月为界，天门在上。','从画幅上端的红日与弯月，看向两阙之间的通道。日月遥遥相对，天门把目光引向更高处。','日中乌 · 月中蟾兔 · 天门',[('painting/moon','弯月中的生灵','moon'),('painting/deity','天界中央神祇','deity'),('painting/sun','日轮中的乌鸟','sun')]),('life','人间','有人迎候，有人相随。','沿着画幅向下，找到手杖与相迎的人群。拄杖者通常被认为是辛追；再往下看，帷幄中还有郑重的送别。','拄杖者 · 侍女 · 祭祀',[('painting/canopy','人物上方的华盖','canopy'),('encounter/envoys','屈膝的迎候者','envoys'),('encounter/xinzhui-maids','辛追与侍女','xinzhui')]),('depth','地下','双掌托举，水府幽深。','目光落到帛画下端：巨人举起双掌，接住上方横板，双鱼在脚下交缠。三重世界，就这样收在一片绢帛之中。','托举巨人 · 横板 · 双鱼',[('painting/earth','上方的横板','earth'),('painting/giant','双掌托举的巨人','giant'),('painting/fish','交缠的双鱼','fish')])]
html='''    <!-- 一画三界：静态内容在前，滚动时间线仅增强视觉。 -->
    <section id="three-realms" class="three-realms" aria-labelledby="three-realms-title">
'''
for i,(key,title,line,copy,note,imgs) in enumerate(stages):
 html+=f'''      <article class="realm-panel realm-panel-{key}" id="three-{key}" aria-labelledby="three-{key}-title">
        <div class="realm-panel-sticky">
          <div class="realm-panel-backdrop" aria-hidden="true"></div>
          <div class="realm-panel-content">
            <header class="three-heading">
              {'<h2 id="three-realms-title">一画三界</h2>' if i==0 else '<p class="three-heading-repeat">一画三界</p>'}
              <p class="three-subtitle">天界 · 人间 · 地下</p>
              <p class="three-english" lang="en">THREE REALMS WITHIN ONE PAINTING</p>
            </header>
            <div class="realm-panel-copy">
              <p class="three-count">0{i+1} / 03</p>
              <h3 id="three-{key}-title">{title}<span>{line}</span></h3>
              <p>{copy}</p>
            </div>
          </div>
          <figure class="realm-panel-art">
'''
 for asset,alt,cls in imgs: html+=f'            <img class="three-part three-{cls}" src="assets/{asset}.webp" alt="{alt}" loading="lazy" decoding="async">\n'
 html+=f'''            <figcaption>{note}</figcaption>
          </figure>
          <div class="three-footer">
            <ol class="three-progress" aria-label="三界阅读进度：{title}">
'''
 for j,name in enumerate(['天界','人间','地下']):html+=f'              <li class="{"is-complete" if j<i else "is-current" if j==i else "is-next"}"'+(' aria-current="step"' if j==i else '')+f'><span>{name}</span><i></i></li>\n'
 html+='            </ol>\n            <p>'+('继续下滑 · 进入五境' if i==2 else '向下读画 · '+('人间' if i==0 else '地下'))+'</p>\n          </div>\n        </div>\n      </article>\n'
html+='    </section>\n\n'
s=s.replace('    <!-- ==================== 02 五境圆台',html+'    <!-- ==================== 02 五境圆台')
s=s.replace('<ol class="decode-list">','<p class="decode-instruction" id="decode-instruction">横向滑动，停在一个问题上。点画入境，循线细读。</p>\n        <ol class="decode-list" tabindex="0" aria-label="五个帛画解码问题，左右滚动浏览" aria-describedby="decode-instruction">')
# keep all five ids, links, questions and original foreground images
entries=[('q4','encounter','手杖、随从与迎候者，勾勒出画中人物的身份。'),('q5','human','沿着人群的朝向，寻找中央陈设与送别的线索。'),('q2','underworld','从举起的双掌，读出画幅下端的承托关系。'),('q3','gate','看两座门阙如何相对，又在中间留出通道。'),('q1','heaven','辨认日轮里的鸟形，再与弯月中的生灵对照。')]
for q,realm,copy in entries:
 s=s.replace(f'<li id="decode-{q}">',f'<li id="decode-{q}" class="decode-slide decode-slide-{realm}">')
 pattern=r'(<li id="decode-'+q+r'".*?<a class="decode-card"[^>]*>)(.*?)(</a>)'
 def change(m):
  body=m[2].replace('<img ','<img class="decode-subject" ',1)
  body=body.replace('<span class="decode-go">解读</span>',f'<span class="decode-description">{copy}</span>\n              <span class="decode-go">进入解读 <span aria-hidden="true">＋</span></span>')
  return m[1]+f'\n              <img class="decode-card-backdrop" src="assets/backgrounds/{"encounter-lakeshore" if realm=="encounter" else realm}.webp" alt="" loading="lazy">'+body+m[3]
 s=re.sub(pattern,change,s,flags=re.S)
a=s.index('    <!-- ==================== 03 帛画解码'); b=s.index('    <!-- ==================== 04 尾章',a)
part=s[a:b]; part=part.replace('      </div>\n    </section>','''        <div class="decode-browse">
          <div class="decode-progress" aria-hidden="true"><span></span></div>
          <nav class="decode-stops" aria-label="直接定位解码卡片">
            <a href="#decode-q4">相迎</a><a href="#decode-q5">祭祀</a><a href="#decode-q2">地下</a><a href="#decode-q3">天门</a><a href="#decode-q1">日月</a>
          </nav>
          <p>左右滑动 · 或点选上方章节</p>
        </div>
      </div>
    </section>''')
s=s[:a]+part+s[b:]
index.write_text(s,'utf-8')
# Replace brittle invisible native audio overlay with a real native player inside a disclosure.
for p in [index,*site.glob('html/**/*.html')]:
 s=p.read_text('utf-8'); home=p==index; prefix='' if home else '../../'
 s=re.sub(r'<div class="sound-dock[^>]*>\s*(<audio.*?</audio>)\s*</div>',lambda m:'<details class="sound-control'+(' sound-control-home' if home else '')+'">\n    <summary>音乐</summary>\n    <div class="sound-player"><p>绢上风 · 原站配乐</p>'+m[1]+'</div>\n  </details>',s,flags=re.S)
 if not home:
  s=s.replace('</head>','<link rel="stylesheet" href="../../css/exhibition-polish.css">\n</head>')
  s=s.replace('<body ', '<body id="top" ',1)
  s=s.replace('<div class="realm-ink-entry"', '<a class="detail-brand" href="../../index.html">一帛入梦</a>\n<div class="realm-ink-entry"',1) if '/realms/' in p.as_posix() else s.replace('<div class="decode-wrap">','<a class="detail-brand" href="../../index.html">一帛入梦</a>\n<main class="decode-wrap" id="main-content">').replace('</div>\n</body>','</main>\n</body>')
 p.write_text(s,'utf-8')
print(site)
