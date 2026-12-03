import sys, textwrap
from PIL import Image, ImageDraw, ImageFont
INK=(20,21,26); BLUE=(34,56,230); WHITE=(255,255,255); MUTED=(170,174,190)
W,H=1080,1350
def card(headline, accent, out, fontdir=__import__("os").path.dirname(__import__("os").path.abspath(__file__))):
    im=Image.new("RGB",(W,H),INK); d=ImageDraw.Draw(im)
    bold=lambda s: ImageFont.truetype(f"{fontdir}/archivo-800.ttf",s)
    reg=lambda s: ImageFont.truetype(f"{fontdir}/archivo-400.ttf",s)
    M=90; maxw=W-2*M
    words=headline.split()
    acc=set(accent.lower().split())
    for size in range(124,56,-4):
        f=bold(size); sp=d.textlength(" ",font=f)
        lines=[[]]; x=0
        for w in words:
            ww=d.textlength(w,font=f)
            if x and x+sp+ww>maxw: lines.append([]); x=0
            lines[-1].append(w); x+= (sp if x else 0)+ww
        lh=int(size*1.08)
        if len(lines)*lh<=H-2*M-260 and all(d.textlength(w,font=f)<=maxw for w in words): break
    total=len(lines)*lh
    y=(H-260-total)//2+60
    # accent matching: contiguous phrase
    hl=headline.lower(); a=accent.lower(); start=hl.find(a); 
    idx=0; pos=0
    for line in lines:
        x=M
        for w in line:
            p=hl.find(w.lower(),pos); pos=p+len(w)
            col=BLUE if (start>=0 and start<=p<start+len(a)) else WHITE
            d.text((x,y),w,font=f,fill=col); x+=d.textlength(w,font=f)+sp
        y+=lh
    # footer logo
    f1=bold(54); f2=reg(54)
    fy=H-M-54
    d.text((M,fy),"kallia",font=f1,fill=WHITE)
    x=M+d.textlength("kallia",font=f1)+8
    d.text((x,fy),"studio",font=f2,fill=MUTED)
    x+=d.textlength("studio",font=f2)+10
    d.ellipse((x,fy+40,x+15,fy+55),fill=BLUE)
    d.rectangle((M,M,M+70,M+10),fill=BLUE)
    im.save(out,quality=92)
if __name__=="__main__":
    card(sys.argv[1],sys.argv[2],sys.argv[3])
