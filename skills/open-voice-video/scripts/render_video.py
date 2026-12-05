#!/usr/bin/env python3
import argparse, json, math, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from PIL import Image,ImageDraw,ImageFont,ImageOps
from voice_clone import clone
from auto_bgm import select
SR,FPS,W,H=24000,24,1080,1920

def ffmpeg():
    if shutil.which('ffmpeg'): return shutil.which('ffmpeg')
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()
def font(size,custom=None):
    for p in [custom,'/System/Library/Fonts/PingFang.ttc','/System/Library/Fonts/STHeiti Medium.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc']:
        if p and Path(p).is_file(): return ImageFont.truetype(str(p),size)
    raise RuntimeError('Provide a font with all required glyphs via --font')
def wrap(d,text,f,width):
    lines=[];cur=''
    for ch in text:
        if ch=='\n' or (cur and d.textlength(cur+ch,font=f)>width):
            lines.append(cur);cur='' if ch=='\n' else ch
        else: cur+=ch
    if cur:lines.append(cur)
    return lines

def frame(scene,text,dest,root,custom):
    if scene.get('image'):
        with Image.open(root/scene['image']) as src: im=ImageOps.fit(src.convert('RGB'),(W,H))
    else:
        im=Image.new('RGB',(W,H),'#fbf8ee');d=ImageDraw.Draw(im)
        for x in range(0,W,40): d.line((x,0,x,H),fill='#e4e6df',width=1)
        for y in range(0,H,40): d.line((0,y,W,y),fill='#e4e6df',width=1)
        d.rounded_rectangle((72,120,1008,1400),radius=28,fill='#fffdf6',outline='#263d69',width=4)
        d.rounded_rectangle((112,190,968,390),radius=20,fill='#f8db82')
        title=scene.get('title',''); f=font(62,custom); lines=wrap(d,title,f,790)
        if len(lines)>2: raise ValueError('Scene title too long; shorten or provide artwork')
        for i,line in enumerate(lines):d.text((144,216+i*75),line,font=f,fill='#243759')
        y=470
        for point in scene.get('bullets',[]):
            f=font(46,custom);ls=wrap(d,point,f,730)
            if y+len(ls)*65>1340: raise ValueError('Scene text too dense; split the scene')
            d.ellipse((130,y+15,150,y+35),fill='#52816e')
            for line in ls:d.text((180,y),line,font=f,fill='#243759');y+=65
            y+=42
    d=ImageDraw.Draw(im)
    for size in (48,44,40,36):
        f=font(size,custom);ls=wrap(d,text,f,900)
        if len(ls)<=2:break
    if len(ls)>2:raise ValueError('Subtitle too long; split narration')
    lh=size+18;top=1660-(len(ls)*lh+48)
    d.rounded_rectangle((60,top,1020,1660),radius=32,fill='#182658')
    for i,line in enumerate(ls):d.text((540,top+24+lh*(i+.5)),line,font=f,fill='white',anchor='mm')
    im.save(dest)
def tc(s):
    h,r=divmod(round(s*1000),3600000);m,r=divmod(r,60000);sec,ms=divmod(r,1000);return f'{h:02}:{m:02}:{sec:02},{ms:03}'
def run(a):
    project=json.loads(a.project.read_text(encoding='utf-8'));root=a.project.resolve().parent
    scenes=project['scenes'];out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    final=out/'video.mp4'
    if final.exists() and not a.overwrite:raise FileExistsError('Output exists; choose new directory or --overwrite')
    if not a.audio_dir and (not a.ref_audio or not a.ref_text_file):raise ValueError('Provide reference audio and transcript, or --audio-dir containing 001.wav, etc.')
    if a.bgm_file and (not a.credit_file or a.bgm!='none'):raise ValueError('Local BGM requires --credit-file and --bgm none')
    t=a.ref_text_file.read_text(encoding='utf-8').strip() if a.ref_text_file else ''
    f=ffmpeg();chunks=[];times=[];subs=[];idx=0
    with tempfile.TemporaryDirectory(dir=out) as td:
        temp=Path(td)
        for scene in scenes:
            segments=scene['segments']
            for k,text in enumerate(segments):
                idx+=1;print(f'Segment {idx}',flush=True)
                p=a.audio_dir/f'{idx:03}.wav' if a.audio_dir else clone(text,a.ref_audio,t,out/'audio_cache',project.get('language','Chinese'),offline=a.offline)
                audio,sr=sf.read(p,dtype='float32',always_2d=True);audio=audio.mean(axis=1)
                if not len(audio) or not np.isfinite(audio).all():raise ValueError(f'Invalid audio {p}')
                if sr!=SR:g=math.gcd(sr,SR);audio=resample_poly(audio,SR//g,sr//g)
                gap=.18 if k==len(segments)-1 else .06;n=math.ceil((len(audio)+round(SR*gap))/(SR//FPS))*(SR//FPS)
                chunks.append(np.pad(audio,(0,n-len(audio))));times.append(n/SR);subs.append(text);frame(scene,text,temp/f'{idx:03}.png',root,a.font)
        if not chunks:raise ValueError('No narration segments')
        sf.write(out/'narration.wav',np.concatenate(chunks),SR,subtype='PCM_16')
        elapsed=0;srt=[];listing=[]
        for i,(text,dur) in enumerate(zip(subs,times),1):
            srt.append(f'{i}\n{tc(elapsed)} --> {tc(elapsed+dur)}\n{text}\n');elapsed+=dur
            listing.extend([f"file '{i:03}.png'",'option framerate 24',f'duration {dur:.9f}'])
        listing.extend([f"file '{idx:03}.png'",'option framerate 24']);(temp/'frames.txt').write_text('\n'.join(listing)+'\n');(out/'captions.srt').write_text('\n'.join(srt),encoding='utf-8')
        args=[f,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(temp/'frames.txt'),'-i',str(out/'narration.wav')];credit=None;music=None
        if a.bgm_file:
            music=a.bgm_file;credit=json.loads(a.credit_file.read_text(encoding='utf-8'))
            if not all(credit.get(k) for k in ('title','author','license','source')):raise ValueError('Missing music credit fields')
        elif a.bgm=='auto':music,credit=select(a.music_cache)
        if music:
            fade=min(2,elapsed/2);start=elapsed-fade
            filters=f'[1:a]aresample=48000,aformat=channel_layouts=mono,asplit=2[voice][side];[2:a]aresample=48000,aformat=channel_layouts=mono,atrim=duration={elapsed},asetpts=PTS-STARTPTS,volume=0.12,afade=t=in:d={min(1,fade)},afade=t=out:st={start}:d={fade}[bg];[bg][side]sidechaincompress=threshold=0.025:ratio=4:attack=20:release=350[duck];[voice][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95:latency=1[a]'
            args+=['-stream_loop','-1','-i',str(music),'-filter_complex',filters,'-map','0:v:0','-map','[a]']
        else:args+=['-map','0:v:0','-map','1:a:0']
        staged=temp/'video.mp4';subprocess.run(args+['-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-r',str(FPS),'-c:a','aac','-b:a','192k','-t',f'{elapsed:.9f}','-movflags','+faststart',str(staged)],check=True)
        if staged.stat().st_size<1000:raise RuntimeError('Invalid output size')
        staged.replace(final)
        if credit:(out/'music-credit.json').write_text(json.dumps(credit,ensure_ascii=False,indent=2),encoding='utf-8')
        elif (out/'music-credit.json').exists():(out/'music-credit.json').unlink()
    print('Created',final,'duration',elapsed,'seconds. Review playback and music rights before publishing.')
def main():
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--ref-audio',type=Path);p.add_argument('--ref-text-file',type=Path);p.add_argument('--audio-dir',type=Path);p.add_argument('--font');p.add_argument('--offline',action='store_true');p.add_argument('--overwrite',action='store_true');p.add_argument('--bgm',choices=['none','auto'],default='none');p.add_argument('--bgm-file',type=Path);p.add_argument('--credit-file',type=Path);p.add_argument('--music-cache',type=Path,default=Path.home()/'.cache/openvoicevideo/music');run(p.parse_args())
if __name__=='__main__':main()
