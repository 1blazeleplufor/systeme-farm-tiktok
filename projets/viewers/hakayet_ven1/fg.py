import numpy as np, sys
from PIL import Image
from rembg import remove, new_session
W,H=1080,1920
bg=np.array(Image.open(sys.argv[1]).convert("RGB").resize((W,H),Image.LANCZOS))
a=np.array(remove(Image.fromarray(bg),session=new_session("isnet-general-use")))[:,:,3].copy()
a[500:690,740:810]=0
Image.fromarray(np.dstack([bg,a])).save(sys.argv[2])
