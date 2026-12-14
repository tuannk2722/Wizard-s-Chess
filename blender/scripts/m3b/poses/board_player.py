"""Player-side camera studies for the R12 lab board."""
import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from board_view import scene,camera,cam,out,tile,clear,add,Vector,bpy
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=95
camera.type='PERSP'
camera.sensor_fit='VERTICAL'
camera.lens=camera.sensor_height/(2*math.tan(math.radians(17)))
folder=out/'player'
folder.mkdir(exist_ok=True)
def view(s,angle,label):
    # Fit an 8x8 box up to 1.65 squares tall, using the same framing at every pitch.
    a=math.radians(angle)
    cy,sy=math.cos(a),math.sin(a)
    corners=[(y*sy+z*cy,-y*cy+z*sy) for y in [-4,4] for z in [0,1.65]]
    slope=math.tan(math.radians(17))*.94
    top=max(y+slope*depth for y,depth in corners)
    bot=min(y-slope*depth for y,depth in corners)
    distance=(top-bot)/(2*slope)
    shift=(top+bot)/2
    cam.location=Vector((0,-cy*distance+sy*shift,sy*distance+cy*shift))*s
    cam.rotation_euler=(math.pi/2-a,0,0)
    scene.render.filepath=str(folder/f'{label}-{angle}.jpg')
    bpy.ops.render.render(write_still=True)
    return [round(k,6) for k in cam.location]
def position(middle):
    pos={}
    for i,f in enumerate('abcdefgh'):
        for j in [1,2,7,8]:
            n='pawn' if j in (2,7) else 'rook knight bishop queen king bishop knight rook'.split()[i]
            pos[f+str(j)]=(n,1 if j>4 else -1)
    if middle:
        for move in 'e2e4 e7e5 g1f3 b8c6 f1c4 f8c5 c2c3 g8f6 d2d3 d7d6 e1g1 h1f1 e8g8 h8f8 f1e1 a7a6 c4b3 c5a7'.split():
            assert move[2:] not in pos
            pos[move[2:]]=pos.pop(move[:2])
    return pos
record={}
for middle in [False,True]:
    for pitch,diagonal in [(72,False),(60,False),(70,False),(60,True)]:
        label=('play' if middle else 'open')+'-'+str(pitch)+('d' if diagonal else '')
        clear()
        s=pitch*.001
        for i in range(8):
            for j in range(8):
                tile(i,j,(i-3.5)*s,(j-3.5)*s,s)
        for cell,(n,sg) in position(middle).items():
            add(n,(ord(cell[0])-97-3.5)*s,(int(cell[1])-4.5)*s,sg,diagonal)
        record[label]={str(angle):view(s,angle,label) for angle in [60,72,44,90]}
        (folder/'cameras.json').write_text(json.dumps(record,indent=2))
