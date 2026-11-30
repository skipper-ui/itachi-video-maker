"""Panel 8: FLUX wrote fake Japanese on the notebook page. Paint it out and hand-write the real line (Reenie Beanie, OFL).
  python3 projects/manga/mawaru/fix08.py   (reads rejected/scene08_gibberish.png, writes scene08.png)"""
import numpy as np, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP='/tmp/claude-0/-home-user-itachi-video-maker/305a9ecf-62de-5ef2-a45d-e2bf942923eb/scratchpad/'
src='output/manga/mawaru/rejected/scene08_gibberish.png'
im=Image.open(src).convert('RGB'); a=np.array(im).astype(float)
g=a.mean(2)
box=(150,200,860,390)  # x0,y0,x1,y1 around the gibberish
m=np.zeros(g.shape,bool); x0,y0,x1,y1=box
m[y0:y1,x0:x1]=g[y0:y1,x0:x1]<150
m[340:430,430:520]=False
mi=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)); m=np.array(mi)>0
# normalized blur fill
w=(~m).astype(float); r=25
def blur(x):
    for ax in (0,1):
        c=np.cumsum(np.pad(x,[(r+1,r) if i==ax else (0,0) for i in range(2)],mode='edge'),axis=ax)
        x=(np.take(c,range(2*r+1,c.shape[ax]),axis=ax)-np.take(c,range(0,c.shape[ax]-2*r-1),axis=ax))/(2*r+1)
    return x
num=np.stack([blur(a[...,c]*w) for c in range(3)],2); den=blur(w)[...,None]
fill=num/np.maximum(den,1e-3)
a[m]=fill[m]
im=Image.fromarray(a.clip(0,255).astype('uint8'))
font=ImageFont.truetype('assets/fonts/ReenieBeanie.ttf',58)
lines=[("Tomorrow, Yuto dies. Again.",0),("Tomorrow, Yuto dies. Again.",2),("Tomorrow, Yuto dies. Again.",4)]
random.seed(3)
layer=Image.new('RGBA',im.size,(0,0,0,0))
y=150
for txt,shake in lines:
    L=Image.new('RGBA',(760,90),(0,0,0,0)); d=ImageDraw.Draw(L); x=10
    for ch in txt:
        d.text((x,10+random.uniform(-shake,shake)),ch,font=font,fill=(28,30,48,235))
        x+=d.textlength(ch,font=font)
    L=L.rotate(5,resample=Image.BICUBIC,expand=False)
    layer.alpha_composite(L,(300,y)); y+=58
layer=layer.filter(ImageFilter.GaussianBlur(0.6))
im=im.convert('RGBA'); im.alpha_composite(layer); im=im.convert('RGB')
im.save('output/manga/mawaru/scene08.png'); 
