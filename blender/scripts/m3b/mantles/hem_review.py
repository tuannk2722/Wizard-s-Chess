"""Compare the approved R5b and lengthened outer cloth at a matched scale."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image
from plates import text,place,BG,FG,AQUA
out=Path(sys.argv[-1])
base=out.parent/'m3b-r5b'
report=json.loads((out/'lengths.json').read_text())
im=Image.new('RGB',(1680,1060),BG)
text(im,26,16,'M3B   /   R5c      •      Độ dài áo ngoài',35,FG,True)
for i,n in enumerate(report):
    row=report[n]
    prior=np.load(base/(n+'-clean.npz'))
    final=np.load(out/(n+'-clean.npz'))
    zone=prior['v'][:,2]>=row['anchor']
    for k in ('v','open'):
        if k in prior:
            assert np.array_equal(prior[k][zone],final[k][zone])
    assert abs(final['v'][:,2].min()-row['inner']+.6)<.001
    y=80+i*487
    title='Vua' if i==0 else 'Tượng'
    text(im,26,y,title+'    /    Gấu ngoài thấp hơn gấu trong 0,60 mm',25,AQUA,True)
    for j,(folder,k,label) in enumerate([(base,'front','R5b'),(out,'front','R5c'),(out,'rear','Sau lưng'),(out,'angle' if i==0 else 'open','Nhìn chếch' if i==0 else 'Vén hai vạt')]):
        place(out if folder==out else base,im,n,k,24+j*414,y+40,393,label)
im.save(out/'review.png')
