"""Crops tools/raw/*.png into the JPG files used by the report and slides (../screenshots/)."""
import os
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); S=os.path.join(H,"raw")+os.sep; D=os.path.join(H,"..","screenshots")+os.sep
def crop(n,box,out=None,maxw=1500):
    im=Image.open(S+n+".png").convert("RGB"); box=(box[0],box[1],box[2],min(box[3],im.height)); im=im.crop(box)
    if im.width>maxw: im=im.resize((maxw,int(im.height*maxw/im.width)),Image.LANCZOS)
    im.save(D+(out or n)+".jpg",quality=88)
crop("home_en",(0,0,1920,1760),"home_en",1500)
if os.path.exists(S+"home_dark.png"): crop("home_dark",(0,0,1920,1200),"home_dark",1300)
for n in ["chat_conv","chat_booking_filled","chat_booked","crisis_en"]: crop(n,(330,0,1590,1200),n,1100)
for n in ["awareness_en","contact_en","privacy_en"]: crop(n,(0,0,1920,1500),n,1400)
crop("mobile_chat",(0,0,780,1688),"mobile_chat",520)
crop("staff_login",(300,300,1620,1000),"staff_login",1100)
crop("staff_dash",(0,0,1920,99999),"staff_dash",1400)
crop("staff_try",(0,0,1920,1800),"staff_try",1400)
print("done")
