from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent.parent/'preview'
F0='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; F1='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def F(n,b=False):return ImageFont.truetype(F1 if b else F0,n,index=3)
im=Image.new('RGB',(1800,1480),'#101925');d=ImageDraw.Draw(im)
d.text((52,28),'KIRA GROVE DOCK  •  v1.0',font=F(58,True),fill='#f6efd9')
d.text((55,106),'Seeeduino v3.0 + Grove Base Shield V2.1   |   76.98 × 60.54 × 24.0 mm',font=F(30),fill='#ccdbe7')
def panel(file,x,y,w,h,title,sub):
 d.rounded_rectangle((x,y,x+w,y+h),radius=18,fill='#253648')
 pic=Image.open(P/file).convert('RGB')
 if file=='top_empty.png':
  # Orthographic top view: 900 px / 95 mm; x increases right, y increases up.
  dd=ImageDraw.Draw(pic)
  scale=900/95
  for idx,(xx,yy) in enumerate([(15.24,50.8),(66.04,35.56),(66.04,7.62)],1):
   px=450+(xx-33)*scale;py=375-(yy-26.67)*scale
   rr=2.85*scale;ri=1.25*scale
   dd.ellipse((px-rr,py-rr,px+rr,py+rr),outline='#b18d43',width=4)
   dd.ellipse((px-ri,py-ri,px+ri,py+ri),outline='#263647',width=3,fill='#263647')
   dd.text((px-12,py+rr+3),str(idx),font=F(21,True),fill='#263647')
 pic.thumbnail((w-20,h-88),Image.Resampling.LANCZOS)
 px=x+(w-pic.width)//2;py=y+10+(h-88-pic.height)//2;im.paste(pic,(px,py))
 d.text((x+18,y+h-70),title,font=F(27,True),fill='#f7f0de')
 d.text((x+18,y+h-34),sub,font=F(19),fill='#bfcfdd')
 return px,py,pic.width,pic.height
panel('assembly.png',52,172,840,562,'裝配示意｜上方完全開放','4 個前插 Grove、12 個頂插 Grove、雙層 PCB')
panel('empty.png',908,172,840,562,'一體式底座｜只印一件','底板 2.4 mm；側後壁 24 mm；前壁半高 12 mm')
panel('front.png',52,750,840,546,'前面｜Mini USB、DC 插頭及開關','左 USB 槽 17 mm｜中間 9 mm 高｜右 DC 槽 16.3 mm')
panel('top_empty.png',908,750,840,546,'底座俯視｜三個原板固定孔','M3 塑膠用自攻螺絲，Ø2.5 mm 盲孔，取板缺口')
d.text((54,1323),'單一有效實體   /   81 項數位驗證通過   /   前面板不遮擋四個側向 Grove',font=F(29,True),fill='#f3e3bb')
d.text((54,1375),'電子元件外形為名義包絡示意；請先核對實際 PCB 疊高、排針及插頭尺寸，並試印裝配。',font=F(24),fill='#aabed0')
im.save(P/'Grove_Dock_v1.0_preview.png',optimize=True)
