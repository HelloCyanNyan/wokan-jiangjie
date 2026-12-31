import subprocess, os, json
from PIL import Image, ImageDraw, ImageFont
proj=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A=os.path.join(proj,'assets')
# 1) process audio: speed 1.35, fades
wav=os.path.join(A,'audio','poem_recite.wav')
mp3=os.path.join(A,'audio','poem_recite_fast.mp3')
raw=os.path.join(A,'audio','poem_recite_fast.wav')
subprocess.run(['ffmpeg','-v','error','-y','-i',wav,'-af','atempo=1.35','-ar','24000','-ac','1',raw],check=True)
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',raw]).decode().strip())
print('audio dur',dur)
# fade audio
proc=os.path.join(A,'audio','poem_recite_final.wav')
subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-af',f'afade=t=in:st=0:d=0.25,afade=t=out:st={dur-1.4:.2f}:d=1.4',proc],check=True)
# save mp3 version for web use (recitation audio on poem slide)
subprocess.run(['ffmpeg','-v','error','-y','-i',proc,'-b:a','64k',os.path.join(A,'audio','poem_recite.mp3')],check=True)
# 2) title & end PNG
def make_text_png(path, title, sub, w=1100, h=230):
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],radius=44,fill=(10,4,30,150),outline=(255,255,255,70),width=2)
    f1=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',96,index=2)
    f2=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',34,index=2)
    b1=d.textbbox((0,0),title,font=f1); b2=d.textbbox((0,0),sub,font=f2)
    x1=(w-(b1[2]-b1[0]))//2; x2=(w-(b2[2]-b2[0]))//2
    d.text((x1,14),title,font=f1,fill=(255,244,200,255))
    d.text((x2,154),sub,font=f2,fill=(255,255,255,235))
    im.save(path)
t1=os.path.join(A,'video','_title.png'); t2=os.path.join(A,'video','_end.png')
make_text_png(t1,'我看 · 穆旦','1938 年 6 月 · 朗诵：茉莉（小米 MiMo TTS）')
make_text_png(t2,'让我的呼吸与自然合流','《我看》穆旦 · 画面：Agnes Video 2.5 Flash')
# 3) compose
D=0.6; N=4
L=(dur+ (N-1)*D)/N
f=round(L/12.256,5)
print('seg len',L,'slow factor',f)
ins=['v1_wind.mp4','v3_run.mp4','v4_finale.mp4','v1_wind.mp4']
args=['ffmpeg','-v','error','-y']
for fn in ins: args += ['-i',os.path.join(A,'video',fn)]
args += ['-i',proc,'-loop','1','-t','5.2','-i',t1,'-loop','1','-t','5.2','-i',t2]
fc=[]
for i,fn in enumerate(ins):
    extra=',hflip,scale=1360:765,crop=1280:720' if i==3 else ''
    fc.append(f'[{i}:v]scale=1280:720,fps=30,setsar=1,format=yuv420p{extra},setpts=(PTS-STARTPTS)*{f}[v{i}]')
off1=L-D; off2=2*L-2*D; off3=3*L-3*D
fc.append(f'[v0][v1]xfade=transition=fade:duration={D}:offset={off1:.3f}[x1]')
fc.append(f'[v2][v3]xfade=transition=fade:duration={D}:offset={off2:.3f}[x2]')
fc.append(f'[x1][x2]xfade=transition=fade:duration={D}:offset={off3:.3f}[x3]')
fc.append(f'[4:a]aresample=44100,afade=t=in:st=0:d=0.2,afade=t=out:st={dur-1.2:.2f}:d=1.2[a]')
fc.append('[5:v]format=rgba,fade=t=in:st=0.5:d=0.8:alpha=1,fade=t=out:st=4.1:d=0.9:alpha=1[tt]')
fc.append(f'[6:v]format=rgba,setpts=PTS+{dur-5.3:.3f}/TB,fade=t=in:st=0.3:d=0.8:alpha=1,fade=t=out:st=4.3:d=0.8:alpha=1[ee]')
fc.append(f'[x3][tt]overlay=x=(W-w)/2:y=62:enable=\'between(t,0,5.1)\'[o1]')
fc.append(f'[o1][ee]overlay=x=(W-w)/2:y=H-h-86:enable=\'between(t,{dur-5.4:.3f},{dur})\'[vout]')
out=os.path.join(A,'video','recitation.mp4')
args += ['-filter_complex',';'.join(fc),'-map','[vout]','-map','[a]','-t',f'{dur:.3f}','-c:v','libx264','-preset','medium','-crf','22','-c:a','aac','-b:a','128k','-movflags','+faststart',out]
print('running ffmpeg...')
r=subprocess.run(args,capture_output=True,text=True)
print('rc',r.returncode, r.stderr[-1200:] if r.returncode else 'ok')
print('out', os.path.getsize(out) if os.path.exists(out) else 'missing')
# 4) poster frame from video
subprocess.run(['ffmpeg','-v','error','-y','-ss','3','-i',out,'-frames:v','1','-q:v','3',os.path.join(A,'img','web','poem-poster.jpg')],check=True)
os.remove(raw)
