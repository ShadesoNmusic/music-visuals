from PIL import Image, ImageDraw
D='/workspace/mv-v4c-stills/'
# centre crop 270x270 of ref (360x640 scaled to 540x960) vs v4c, x2 upscale
tiles=[]
for n in (370,390):
  for lab,f in (('REF f%d'%n,D+'ref/p3_%04d.png'%n),('v4c f%d'%n,D+'sbs/v%04d.png'%n)):
    im=Image.open(f).convert('RGB').resize((540,960))
    c=im.crop((135,345,405,615)).resize((540,540),Image.NEAREST)
    d=ImageDraw.Draw(c); d.rectangle((0,0,130,22),fill=(0,0,0)); d.text((6,5),lab,fill=(255,255,255))
    tiles.append(c)
s=Image.new('RGB',(1080,1080))
for i,t in enumerate(tiles): s.paste(t,((i%2)*540,(i//2)*540))
s.save(D+'closeup-crop-v4c-vs-ref-f370-f390.png')
# idle crop: punch3_100 vs v4c idle
a=Image.open('/workspace/slowmo/refs-raw/punch3_100.png').convert('RGB').resize((540,960)); b=Image.open(D+'01-idle.png').convert('RGB')
s=Image.new('RGB',(1080,540))
for i,(lab,im) in enumerate((('REF punch3_100',a),('v4c idle',b))):
  c=im.crop((135,345,405,615)).resize((540,540),Image.NEAREST); d=ImageDraw.Draw(c); d.rectangle((0,0,130,22),fill=(0,0,0)); d.text((6,5),lab,fill=(255,255,255)); s.paste(c,(540*i,0))
s.save(D+'closeup-crop-v4c-idle-vs-punch3_100.png')
