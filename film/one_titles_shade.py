from titles import *
def shade(im,o):
    sh=o.getchannel("A").resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(14)).point(lambda v:min(165,int(v*1.6))).resize((W,H),3); g=Image.new("RGBA",(W,H),(0,0,0,0)); g.putalpha(sh); im=im.convert("RGBA"); im.alpha_composite(g); im.alpha_composite(o); return im.convert("RGB")
