"""Encode only the 4s opening. No Blender module needed. Requires FFmpeg with libx264."""
import subprocess,pathlib,sys,json,statistics,os
R=pathlib.Path(__file__).resolve().parent.parent
os.chdir(R)
V='样片/万门之境_风入球场_横屏4秒.mp4'
STILL='样片/万门之境_横版定帧.png'
def ff(*args):
 subprocess.run(['ffmpeg','-loglevel','error','-hide_banner','-y',*args],check=True)
def film(count=96):
 for i in range(1,count+1):
  p=R/'临时/frames'/f'frame_{i:04d}.png'
  if not p.exists() or p.stat().st_size<100000:raise ValueError(f'缺少第 {i} 帧')
 # Gentle shadow lift for handheld viewing. Edge-aware temporal smoothing before 4:2:0 conversion.
 filt="curves=all='0/0.005 0.07/0.081 0.16/0.176 0.32/0.331 0.56/0.56 1/1',scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=yuv444p,atadenoise=0a=.014:0b=.027:1a=.012:1b=.024:2a=.012:2b=.024:s=5:0s=1.15:1s=1.05:2s=1.05,unsharp=3:3:.205:3:3:0,format=yuv420p,setsar=1"
 dest=V if count==96 else '临时/code_test.mp4'
 ff('-framerate','24','-start_number','1','-i','临时/frames/frame_%04d.png','-frames:v',str(count),'-an','-vf',filt,'-c:v','libx264','-crf','14','-preset','slow','-threads','4','-tune','film','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-tag:v','avc1','-movflags','+faststart',dest)
 if count!=96:return
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,duration,pix_fmt,avg_frame_rate,color_space','-of','json',V]))
 stream=probe['streams'][0]
 assert (stream['width'],stream['height'],stream['nb_read_frames'],stream['avg_frame_rate'])==(1280,630,'96','24/1')
 raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i',V,'-vf','scale=320:158:in_color_matrix=bt709,format=gray','-f','rawvideo','-'])
 total=320*158
 assert len(raw)==total*96
 frames=[raw[t*total:(t+1)*total] for t in range(96)]
 means=[sum(f)/total for f in frames]
 diffs=[sum(abs(a-b) for a,b in zip(f,g))/total for f,g in zip(frames,frames[1:])]
 def summary(a):return [round(v,4) for v in (min(a),statistics.median(a),max(a))]
 probe['mean_8bit_luma_min_median_max']=summary(means)
 probe['adjacent_delta_min_median_max']=summary(diffs)
 probe['dark_fraction_at_or_below_4']=round(sum(i<=4 for i in raw)/len(raw),5)
 probe['samples']='FFmpeg decoded, BT.709 to 320 x 158 gray'
 assert min(diffs)>0
 print(json.dumps(probe,indent=2))
 (R/'检查/视频核对.json').write_text(json.dumps(probe,indent=2))
 ff('-i',V,'-vf',r"select=eq(n\,0)+eq(n\,47)+eq(n\,95),scale=390:192:flags=lanczos:in_color_matrix=bt709,format=rgb24,tile=1x3:padding=8:color=0x080f18",'-frames:v','1','检查/手机_390宽_首中尾.png')
 ff('-i',V,'-vf',r"select=eq(n\,0)+eq(n\,47)+eq(n\,95),scale=iw:ih:in_color_matrix=bt709,format=rgb24,tile=1x3:padding=8:color=0x080f18",'-frames:v','1','检查/横屏_首中尾.png')
def compare():
 for src,out in [(STILL,'样片/万门之境_左参考_右实渲.png'),('检查/01_灰模.png','检查/02_左参考_右灰模.png')]:
  ff('-i','参考/用户原图.png','-i',src,'-filter_complex','[0]crop=1456:716:0:50,format=rgb24,pad=1468:716:0:0:color=0x0b1016[r];[1]scale=1456:716:flags=lanczos,format=rgb24[o];[r][o]hstack=2','-frames:v','1',out)
 ff('-i',STILL,'-vf','scale=1456:716:flags=lanczos,format=rgb24','-frames:v','1','检查/定帧_参考图尺寸.png')
 ff('-i',STILL,'-vf','scale=390:192:flags=lanczos,format=rgb24','-frames:v','1','检查/定帧_390宽.png')
if __name__=='__main__':
 if 'preview' in sys.argv:film(12)
 else:
  if 'compare' not in sys.argv:film()
  if 'film' not in sys.argv:compare()
