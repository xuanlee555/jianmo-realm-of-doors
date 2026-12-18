"""Audit encoded media, not a render proxy. Compare same timecodes from both delivery MP4s."""
from pathlib import Path
from subprocess import check_output,run as spawn
import json,array,os,sys,math,statistics
R=Path(__file__).resolve().parent.parent;os.chdir(R)
D=Path('审片')
V0=D/'万门之境_合片初剪.mp4'
V1=Path('成片/万门之境_回声_18秒.mp4')
VM=Path('母版/万门之境_回声_ProRes422HQ.mov')
final='release' in sys.argv
def ff(*args):return check_output(['ffmpeg','-loglevel','error','-nostdin','-xerror','-y',*args])
def getinfo(p):
 d=json.loads(check_output(['ffprobe','-loglevel','error','-count_frames','-show_entries','stream=codec_name,width,height,avg_frame_rate,duration,sample_rate,channels,nb_read_frames,color_space,pix_fmt','-of','json',p]))
 d["bytes"]=p.stat().st_size
 v,a=d['streams']
 assert (v['width'],v['height'],v['avg_frame_rate'],v['nb_read_frames'])==(1280,630,'24/1','432')
 assert abs(float(v['duration'])-18)<.01 and a['channels']==2 and a['sample_rate']=='48000' and abs(float(a['duration'])-18)<.01
 return d
def block(n):return round(n,4)
def data(p):
 report=getinfo(p)
 b=ff('-i',p,'-an','-vf','scale=256:126:in_color_matrix=bt709:flags=area,format=gray','-f','rawvideo','-')
 n=256*126
 assert len(b)==432*n
 frames=[b[i:i+n] for i in range(0,len(b),n)]
 means=[sum(f)/n for f in frames]
 delta=[sum(abs(x-y) for x,y in zip(a,c))/n for a,c in zip(frames,frames[1:])]
 assert min(delta)>.001
 report['解码画面']=len(frames)
 report['首闪帧']=1+means.index(max(means[:115]))
 report['相邻帧平均亮度差最小值']=block(min(delta))
 report['第119至123帧平均亮度']=[block(x) for x in means[118:123]]
 report['第119至123帧相邻帧绝对差']=[block(x) for x in delta[118:122]]
 report['续拍段最大相邻帧差及帧号']=[block(max(delta[119:])),120+delta[119:].index(max(delta[119:]))]
 report['云开各段亮度']={str(i):block(means[i-1]) for i in [310,320,330,340,350,360,370,380,390,400,410,420,432]}
 samples=array.array('f',ff('-i',p,'-vn','-f','f32le','-ac','1','-ar','48000','-'))
 rms=[math.sqrt(sum(x*x for x in samples[i:i+240])/240) for i in range(0,18*48000,240)]
 hit=next(i for i in range(775,842) if rms[i]>.148)
 report['主雷声秒']=round(.005*hit,4)
 report['声光间隔秒']=round(hit*.005-(report['首闪帧']-1)/24,4)
 report['跨5秒每100毫秒的均方根']=[block(math.sqrt(sum(x*x for x in rms[i:i+20])/20)) for i in range(940,1060,20)]
 report['末300毫秒的均方根']=[block(math.sqrt(sum(x*x for x in rms[i:i+20])/20)) for i in range(3540,3600,20)]
 assert report['首闪帧']==87 and .33<report['声光间隔秒']<.42
 return report
def sheet(p,frames,w,h,n,fn):
 sel='+'.join('eq(n\\,%s)'%(x-1) for x in frames)
 filt=f'select={sel},scale={w}:{h}:in_color_matrix=bt709:flags=lanczos,format=rgb24,tile={n}x{len(frames)//n}:padding=4:color=0x090e16'
 ff('-i',p,'-vf',filt,'-frames:v','1',D/fn)
def review(p,label):
 summary=data(p)
 print(json.dumps(summary,ensure_ascii=False,indent=2))
 (D/f'{label}核验.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
 sheet(p,[1,22,45,68,87,110,120,152,176,194,209,219,234,250,263,282,304,320,336,351,364,378,398,432],398,196,4,label+'全片.png')
 sheet(p,[118,119,120,121,122,123],520,256,2,label+'交接.png')
 sheet(p,[196,212,227,259,285,305],550,271,2,label+'开门.png')
 sheet(p,[310,331,345,361,375,391,409,432],554,273,2,label+'云开.png')
 sheet(p,[1,87,120,175,221,274,339,369,395,432],390,192,2,label+'小屏.png')
 ff('-i',p,'-vf','select=eq(n\\,119)+eq(n\\,120)+eq(n\\,221)+eq(n\\,265)+eq(n\\,354)+eq(n\\,405)+eq(n\\,431),scale=iw:ih:in_color_matrix=bt709,format=rgb24','-fps_mode','vfr',str(D/f'{label}_检视%02d.png'))
if final:
 review(V1,'精修')
 assert V1.stat().st_size<49000000
 master=getinfo(VM);ff('-i',VM,'-f','null','-')
 (D/'母版核验.json').write_text(json.dumps(master,indent=2))
 frames=[120,221,269,357,406,432]
 for i in frames:
  filt=f'select=eq(n\\,{i-1}),scale=1280:630:in_color_matrix=bt709:flags=lanczos,format=rgb24'
  ff('-i',V0,'-i',V1,'-filter_complex',f'[0:v]{filt},pad=1292:630:0:0:color=0x090e16[a];[1:v]{filt}[b];[a][b]hstack','-frames:v','1',D/f'左初剪右精修_{i}.png')
 ff('-pattern_type','glob','-i',str(D/'左初剪右精修_*.png'),'-vf','scale=1440:353:flags=lanczos,tile=1x6:padding=4:color=0x080d16','-frames:v','1',D/'正片精修对照.png')
else:review(V0,'初剪')
