"""Pack the 32 Blender frames into a portable offline review."""
from pathlib import Path
import base64,sys,json
from PIL import Image,ImageDraw,ImageFont
out=Path(sys.argv[1])
folder=out/'player'
frames={f.stem:'data:image/jpeg;base64,'+base64.b64encode(f.read_bytes()).decode() for f in folder.glob('*.jpg')}
assert len(frames)==32
html="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>R12 • Góc nhìn người chơi</title>
<style>
*{box-sizing:border-box}body{background:#111920;color:#edf2f4;font:15px system-ui;margin:0 auto;max-width:1700px;padding:1.4vw}header,nav,section{display:flex;align-items:center;flex-wrap:wrap;gap:12px}header{justify-content:space-between}h1{font-size:21px;margin:0}small,footer{color:#b8c8cf}nav{margin:14px 0}label{display:flex;align-items:center;gap:7px}select,button{font:inherit;background:#253340;color:white;border:1px solid #485763;border-radius:8px;padding:7px}button{cursor:pointer}button:hover{background:#385068}main{position:relative;width:min(100%,128vh);margin:auto}img{display:block;width:100%;aspect-ratio:16/9;border-radius:8px}#left{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}#line{position:absolute;top:0;height:100%;left:50%;border-left:2px solid #7cedd2;pointer-events:none}#slide{position:absolute;inset:0;opacity:0;cursor:ew-resize;width:100%;height:100%;margin:0}#slide:focus-visible~#line{border-color:orange}b{position:absolute;top:2%;padding:7px;background:#15202ee6;border-radius:6px;pointer-events:none}#a{left:1.3%;color:#ffce95}#b{right:1.3%;color:#9ce3d9}section{justify-content:center;margin:10px 0}footer{text-align:center;font-size:13px}#note{color:#b4e2d7;text-align:center;margin:8px} @media(max-width:700px){body{font-size:12px}nav{gap:6px}h1{font-size:17px}b{font-size:10px}}
</style>
<header><h1>R12　/　Góc nhìn người chơi</h1><small>Phía Trắng · 16∶9 · Phối cảnh 34° · Mẫu tĩnh</small></header>
<nav><label>Thế cờ<select id="pos"><option value="open">Khai cuộc</option><option value="play">Sau 8…Ba7</option></select></label>
<label>Góc nâng<select id="angle"><option>44°</option><option selected>60°</option><option>72°</option><option>90°</option></select></label>
<label>Trái<select id="one"></select></label><label>Phải<select id="two"></select></label><button id="reset">Đặt lại</button></nav>
<main><img id="right" alt="Phương án bên phải"><img id="left" alt="Phương án bên trái"><input type="range" id="slide" min="0" max="100" aria-label="Ranh giới so sánh"><div id="line"></div><b id="a"></b><b id="b"></b></main>
<section><button data-v="100">Chỉ trái</button><button data-v="50">Chia đôi</button><button data-v="0">Chỉ phải</button><small>Kéo trực tiếp trên bàn để so sánh</small></section>
<div id="note"></div><footer>Giữ cùng tỷ lệ bàn trên màn hình ở mỗi góc. Mã chéo chỉ thay đổi hướng. Màu và ánh sáng dùng để đối chiếu.</footer>
<script>
const frames=FRAMES, el=id=>document.getElementById(id), labels={'60':'60 mm','60d':'60 mm · Mã chéo','70':'70 mm','72':'72 mm'};
for (const id of ['one','two'])for (const k of ['60','60d','70','72'])el(id).add(new Option(labels[k],k));
function split(x){el('slide').value=x;el('line').style.left=x+'%';el('left').style.clipPath='inset(0 '+(100-x)+'% 0 0)';el('a').hidden=x==0;el('b').hidden=x==100;el('line').hidden=x==0||x==100}
function show(){const t=parseInt(el('angle').value);for(const [id,img,tag] of [['one','left','a'],['two','right','b']]){const k=el(id).value;el(img).src=frames[el('pos').value+'-'+k+'-'+t];el(tag).textContent=labels[k]}
el('note').textContent={44:'Quan sát độ che giữa hàng quân và hàng Tốt.',60:'Góc đề xuất để chơi. So khoảng trống giữa các quân ở hai hàng gần nhất.',72:'Góc cao giúp tách các hàng phía xa. Chi tiết thân người ít thấy hơn.',90:'Nhìn thẳng xuống theo phối cảnh. Tập trung vào vị trí từng ô.'}[t]}
function reset(){el('one').value='60';el('two').value='72';el('pos').value='open';el('angle').selectedIndex=1;split(50);show()}
document.querySelectorAll('select').forEach(s=>s.onchange=show);document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>split(b.dataset.v));el('slide').oninput=e=>split(e.target.value);el('reset').onclick=reset;reset()
</script></html>"""
(out/'player.html').write_text(html.replace('FRAMES',json.dumps(frames)),encoding='utf8')
font=lambda size:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',size)
for kind,cols in [('sizes',[('60',60),('60d',60),('70',60),('72',60)]),('angles',[('72',a) for a in [44,60,72,90]])]:
    im=Image.new('RGB',(2220,1480),'#14212c')
    draw=ImageDraw.Draw(im)
    draw.text((34,18),'R12    /    '+('Khai cuộc   •   góc 60°' if kind=='sizes' else 'Sau 8…Ba7   •   ô 72 mm'),font=font(42),fill='#f3dbb9')
    for i,(pitch,angle) in enumerate(cols):
        x=30+i%2*1095
        y=93+i//2*686
        label=('60 mm   /   Mã chéo 45°' if pitch=='60d' else pitch+' mm') if kind=='sizes' else str(angle)+'°'
        draw.text((x,y),label,font=font(33),fill='#92ddce')
        key='open' if kind=='sizes' else 'play'
        im.paste(Image.open(folder/f'{key}-{pitch}-{angle}.jpg').resize((1060,596),Image.Resampling.LANCZOS),(x,y+57))
    im.save(out/('player-'+kind+'.jpg'),quality=95)
