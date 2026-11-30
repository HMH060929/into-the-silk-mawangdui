import sys, pathlib, subprocess, re
sys.path.insert(0, str(pathlib.Path('.work-tools').resolve()))
import imageio_ffmpeg
from PIL import Image, ImageDraw
out=pathlib.Path('交付检查/关键帧')
ff=imageio_ffmpeg.get_ffmpeg_exe()
for n,p in enumerate(sorted(pathlib.Path('.').glob('*.mp4')),1):
    meta=subprocess.run([ff,'-i',str(p)],capture_output=True).stderr.decode('utf-8','replace')
    d=re.search(r'Duration: (\d+):(\d+):(\d+\.\d+)',meta); dur=int(d[1])*3600+int(d[2])*60+float(d[3])
    print(n,p.name,dur)
    images=[]
    for j in range(20):
        sec=dur*(j+.25)/20
        dest=out/f'video{n}-{j:02d}.webp'
        subprocess.run([ff,'-y','-ss',str(sec),'-i',str(p),'-frames:v','1','-vf','scale=480:-1',str(dest)],capture_output=True,check=True)
        im=Image.open(dest).convert('RGB'); tile=Image.new('RGB',(480,300),'#172324'); tile.paste(im,(0,24)); ImageDraw.Draw(tile).text((10,5),f'{int(sec)//60:02d}:{int(sec)%60:02d}',fill='white'); images.append(tile)
    sheet=Image.new('RGB',(1920,1500),'#172324')
    for j,im in enumerate(images):sheet.paste(im,((j%4)*480,(j//4)*300))
    sheet.save(out/f'video{n}-contact.webp')
