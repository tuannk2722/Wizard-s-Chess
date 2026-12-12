"""Contact sheets and numerical checks for the R4 neutral study."""
from pathlib import Path
import sys,json,hashlib,re
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from sections import names,cuts

title=dict(zip(names,['Vua','Hậu','Tượng','Xe','Kỵ sĩ']))
bg,fg,old,new,dim='#101f2d','#f4faf8','#f5b47b','#71daca','#a5c1d6'


def note(im,x,y,label,size=22,color=fg,bold=False):
    face='segoeuib' if bold else 'segoeui'
    ImageDraw.Draw(im).text((x,y),label,fill=color,font=ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',size))


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def num(value):
    return f'{value:.2f}'.replace('.',',')


def paste(im,path,x,y,size):
    shot=Image.open(path)
    im.paste(shot.resize((size,size),Image.Resampling.LANCZOS),(x,y))


def sections(out,n,side,im,x,y):
    d=dict(np.load(out/(n+'-figure.npz')))
    j=read(out/(n+'-joints.json'))[side]
    valid=np.zeros(len(d['v']),bool)
    valid[d[side+'arm']]=True
    f=d['f'][valid[d['f']].all(1)]
    v=(d['v']-np.array(j['center']))@np.array(j['basis'])/j['scales']
    contours=cuts(v,f,6.90)
    draw=ImageDraw.Draw(im)
    for k in contours:
        draw.polygon([(x+180+31*u,y+90-31*w) for u,w in k],fill='#254955',outline=new,width=2)
    note(im,x+25,y+132,'5 vòng ngón trên cùng lát cắt',20,new)


def plates(out):
    main=Image.new('RGB',(1650,1585),bg)
    note(main,26,14,'M3B    /    R4      •      Vai, ống tay áo và bàn tay',37,fg,True)
    note(main,27,72,'Cùng góc và tỉ lệ trong mỗi cặp ảnh. Ảnh cận lòng bàn tay đã ẩn vạt dưới.',23,dim)
    for i,n in enumerate(names):
        path=lambda k:out/'views'/(n+'-'+k+'.png')
        qa=read(out/(n+'-qa.json'))['joints']
        x=26+i*322
        note(main,x,121,title[n],26,fg,True)
        for j,(key,caption) in enumerate([('L-old','R3   /   Trước chỉnh'),('L-new','R4   /   Lòng bàn tay'),
                                          ('arm-new','R4   /   Mặc áo'),('inside','R4   /   Ẩn ống tay')]):
            y=173+344*j
            paste(main,path(key),x,y,302)
            note(main,x,y+304,caption,21,old if not j else new,True)
        plate=Image.new('RGB',(1670,1570),bg)
        note(plate,26,16,title[n]+'    /    Hai bàn tay và khoảng hở dưới ống tay',34,fg,True)
        note(plate,26,73,'R3 và R4 dùng chung góc máy. Trái và phải tính theo phía của nhân vật.',22,dim)
        for j,side in enumerate('LR'):
            y=127+j*522
            label=['Trái','Phải'][j]
            for col,(suffix,cap) in enumerate([('old','R3'),('new','R4'),('new-back','Mu bàn tay'),('new-cuff','Cửa tay áo')]):
                xx=24+col*410
                paste(plate,path(side+'-'+suffix),xx,y,392)
                note(plate,xx,y+396,label+'   /   '+cap,21,old if not col else new,True)
            row=qa[side]
            note(plate,24,y+441,'Khe tay–áo nhỏ nhất trong vùng đo   '+num(row['minimum'])+
                 ' mm      •      Khe giữa các ngón trên lát cắt   '+num(row['digit_gap'])+' mm',22,dim)
        for col,(key,cap) in enumerate([('arm-old','R3   /   Vai và nách'),('arm-new','R4   /   Vai và nách'),('inside','R4   /   Bên trong')]):
            xx=24+col*410
            paste(plate,path(key),xx,1155,358)
            note(plate,xx,1517,cap,21,fg)
        sections(out,n,'L',plate,1240,1240)
        note(plate,1265,1424,'Tay trái   /   Lát ngang',21,dim)
        plate.save(out/(n+'-review.png'))
    main.save(out/'review.png')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def prior(folder):
    lines=(folder/'SHA256SUMS.txt').read_text().splitlines()
    for line in lines:
        digest,path=line.split('  ',1)
        assert sha(folder/path)==digest,path
    return len(lines)


def verify(out):
    assert read(out/'source-integrity.json')['identical']
    print('R3',prior(out.parent/'m3b-r3'),'R2',prior(out.parent/'m3b-r2'))
    elbow=read(out/'elbow.json')
    for side in 'LR':
        assert [d['degrees'] for d in elbow[side]]==[30,45,50,55,60]
        assert all(not val for d in elbow[side] for k,val in d.items() if k!='degrees')
    counts=read(out/'mesh-counts.json')
    web=read(out/'browser.json')
    folds=read(out/'folds.json')
    for n in names:
        fingers=read(out/'fingers.json')[n]
        data=read(out/(n+'-qa.json'))
        assert not folds[n]['crossings']
        for kind in ('figure','fabric','sleeveL','sleeveR'):
            row=data[kind]
            assert row['nonmanifold']==row['winding']==row['new_self_intersections']==0,(n,kind)
            if kind=='fabric':
                # The inherited skirt can have a different genus from a sleeve.
                base=read(out.parent/'m3b-r3'/(n+'-qa.json'))['cloth']
                for key in ('boundary','vertices','faces'):
                    assert row[key]==base[key]
            else:
                assert row['euler']==(2 if kind=='figure' else 0)
        assert data['figure']['boundary']==0
        for side,b in data['joints'].items():
            assert len(fingers[side])==5
            assert all(min(d['min_distance'])>0 for d in fingers[side])
            assert b['digits']==5 and b['digit_gap']>0 and b['minimum']>0
            assert b['after']>=b['before']-.10 and b['seam']<.0001
            assert data['sleeve'+side]['boundary']==b['seam_count']+b['lip_count']
            for key in ('self_arm','self_sleeve','arm_body','sleeve_body','arm_sleeve','arm_fabric','sleeve_fabric'):
                assert not b[key],(n,side,key)
            print(n,side,b['minimum'],b['digit_gap'],b['probe'])
        row=web[n]
        assert not row['errors'] and not row['actual']['error']
        assert row['actual']['triangles']==sum(counts[n].values())
        assert row['actual']['visible']==data['figure']['faces']
        assert row['validator']['numErrors']==row['validator']['numWarnings']==0
    sums={p.relative_to(out).as_posix():sha(p) for p in sorted(out.rglob('*'))
          if p.is_file() and p.name not in ('audit.log','SHA256SUMS.txt')}
    (out/'SHA256SUMS.txt').write_text(''.join(f'{v}  {k}\n' for k,v in sums.items()))
    for doc in out.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf-8-sig')):
            assert (out/link).exists(),link
    print('PASS',len(sums),'output hashes')


if __name__=='__main__':
    out=Path(sys.argv[1])
    if '--verify' in sys.argv:
        verify(out)
    else:
        plates(out)
