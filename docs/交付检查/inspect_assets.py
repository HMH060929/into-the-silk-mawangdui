import sys,pathlib,subprocess
sys.path.insert(0,str(pathlib.Path('.work-tools').resolve()))
from PIL import Image,ImageDraw
import imageio_ffmpeg
p=next(pathlib.Path('.').glob('汉梦*.mp4')); ff=imageio_ffmpeg.get_ffmpeg_exe()
for sec in [24,27,33.5,35]:
 dest=pathlib.Path('交付检查/关键帧')/f'ref-{sec}.webp'
 subprocess.run([ff,'-y','-ss',str(sec),'-i',str(p),'-frames:v','1',str(dest)],capture_output=True,check=True)
 im=Image.open(dest); print(im.size)
 # Crop only the recorded website, excluding the browser developer tools.
 im.crop((int(im.width*.10),int(im.height*.23),int(im.width*.34),im.height)).save(dest)
site=next(x for x in pathlib.Path('.').iterdir() if x.is_dir() and (x/'index.html').exists())
files=list((site/'assets/fullframe').glob('*.webp'))
sheet=Image.new('RGB',(1000,((len(files)+4)//5)*280),'#172b2b')
for i,p in enumerate(files):
 im=Image.open(p); im.thumbnail((190,245)); x=(i%5)*200;y=(i//5)*280;sheet.paste(im,(x,y),im if im.mode=='RGBA' else None); ImageDraw.Draw(sheet).text((x,y+250),p.stem,fill='white')
sheet.save('交付检查/素材预览.webp')
