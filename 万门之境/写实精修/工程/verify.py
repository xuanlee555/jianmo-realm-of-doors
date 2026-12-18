"""Check the actual muxed samples and compare the same decoded timecodes. Python 3, FFmpeg only."""
from pathlib import Path
from subprocess import check_output as run
from math import sqrt,cos,sin
import array,json,sys,statistics,os
R=Path(__file__).resolve().parent.parent
os.chdir(R)
base=R.parent/'雷雨版'
v0=base/'样片/万门之境_147号门_雷雨有声.mp4'
v1=R/'样片/万门之境_147号门_写实精修.mp4'
out=R/'对照';out.mkdir(exist_ok=True)
def ff(*args):return run(['ffmpeg','-loglevel','error','-xerror','-y',*args])
def measure(p):
 probe=json.loads(run(['ffprobe','-v','error','-show_entries','stream=width,height,codec_name,avg_frame_rate,duration,sample_rate,channels','-of','json',p]))
 vs,au=probe['streams']
 assert (vs['width'],vs['height'],vs['avg_frame_rate'],float(vs['duration']))==(1280,630,'24/1',5.0)
 assert float(au['duration'])==5. and au['channels']==2
 frames=ff('-i',p,'-an','-vf','scale=320:158:flags=area:in_color_matrix=bt709,format=gray','-f','rawvideo','-')
 n=320*158
 assert len(frames)==120*n
 luma=[frames[i*n:(i+1)*n] for i in range(120)]
 def mean(f):return sum(f)/len(f)
 avg=list(map(mean,luma))
 peak=avg.index(max(avg[79:97]))
 diff=[sum(abs(i-j) for i,j in zip(a,b))/n for a,b in zip(luma,luma[1:])]
 assert min(diff)>.05 and peak==86
 s=array.array('f',ff('-i',p,'-vn','-f','f32le','-ac','1','-ar','48000','-'))
 windows=[sqrt(sum(v*v for v in s[t:t+240])/240) for t in range(0,240000,240)]
 pos=next(i for i in range(770,850) if windows[i]>.156)
 delay=pos*.005-peak/24
 assert .328<delay<.440
 def lumas(frame):
  lit=luma[frame-1]
  return {region:round(mean([lit[j*320+i] for j in range(y,y+h) for i in range(x,x+w)]),2) for region,(x,y,w,h) in {'门心':(144,86,24,29),'左门阵':(10,20,60,74),'右门阵':(250,20,60,74),'草地':(32,147,256,9)}.items()}
 probe.update(dict(解码帧数=120,最小相邻帧平均亮度差=round(min(diff),4),闪电峰值帧=peak+1,闪电秒=round(peak/24,4),主雷首次越过阈值秒=round(pos*.005,4),雷声延后秒=round(delay,4),末帧亮度=lumas(120),闪电帧亮度=lumas(87)))
 return probe
def match():
 path=json.loads((R/'检查/相机.json').read_text())
 table=[list(map(float,s.split())) for s in (base/'工程/镜头轨迹.txt').read_text().splitlines()];d=0
 assert len(table)==len(path)==120
 for a,b in zip(table,path):
  assert a[0]==b[0]
  d=max(d,max(abs(a[i]-b[j]) for i,j in [(1,7),(2,8),(5,1),(6,2),(7,3)]))
  x,y,z=b[4:7]
  # world-to-camera 3x3 inverse of X then Y then Z rotation
  rot=[[cos(z)*cos(y),sin(z)*cos(y),-sin(y)],[cos(z)*sin(y)*sin(x)-sin(z)*cos(x),sin(z)*sin(y)*sin(x)+cos(z)*cos(x),cos(y)*sin(x)],[cos(z)*sin(y)*cos(x)+sin(z)*sin(x),sin(z)*sin(y)*cos(x)-cos(z)*sin(x),cos(y)*cos(x)]]
  d=max(d,max(abs(rot[i][j]-a[14+i*4+j]) for i in range(3) for j in range(3)))
 assert d<.00001,d
 return d
record={'相机逐帧最大误差':match(),'雷雨版':measure(v0)}
if 'early' not in sys.argv:
 record['写实精修']=measure(v1)
 pics=[]
 for i,(f,name) in enumerate([(1,'门锁'),(45,'拉远'),(87,'闪电')],1):
  label=f'{i:02d}_{name}_F{f:03d}_左雷雨右精修.png';pics.append(out/label)
  # identical frame numbering in both encoded movies. Scale in independent chains.
  ss=f"select=eq(n\\,{f-1}),scale=1280:630:in_color_matrix=bt709,format=rgb24"
  ff('-i',v0,'-i',v1,'-filter_complex',f'[0:v]{ss},pad=1290:630:0:0:color=0x060c14[a];[1:v]{ss}[b];[a][b]hstack','-frames:v','1',out/label)
  ff('-i',v1,'-vf',ss,'-frames:v','1',R/'检查'/f'精修_{f:03d}.png')
 ff('-i',pics[0],'-i',pics[1],'-i',pics[2],'-filter_complex','[0]pad=iw:ih+10:0:0:color=0x060c14[q];[1]pad=iw:ih+10:0:0:color=0x060c14[t];[q][t][2]vstack=3,scale=1799:1337:flags=lanczos','-frames:v','1',out/'三组对照_左雷雨右精修.png')
 (R/'检查/编码后核对.json').write_text(json.dumps(record,indent=2,ensure_ascii=False))
print(json.dumps(record,indent=2,ensure_ascii=False))
