#!/usr/bin/env python3
import argparse, hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import soundfile as sf
MODEL = 'mlx-community/Qwen3-TTS-12Hz-1.7B-Base-4bit'

def clone(text, ref, transcript, cache, lang='Chinese', model=MODEL, offline=False):
    ref, cache = Path(ref), Path(cache)
    if not text.strip() or not transcript.strip() or sf.info(ref).duration <= .25:
        raise ValueError('Nonempty narration, exact reference transcript, and valid audio required')
    cache.mkdir(parents=True, exist_ok=True)
    digest=hashlib.sha256(ref.read_bytes()+('\0'.join([model,lang,transcript,text])).encode()).hexdigest()
    dest=cache/(digest+'.wav')
    if dest.exists():
        try:
            if sf.info(dest).duration>.25: return dest
        except Exception: pass
    env=os.environ.copy()
    if offline: env.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    with tempfile.TemporaryDirectory(dir=cache) as td:
        subprocess.run([sys.executable,'-m','mlx_audio.tts.generate','--model',model,'--ref_audio',str(ref.resolve()),'--ref_text',transcript,'--lang_code',lang,'--text',text,'--output_path',td,'--file_prefix','voice','--join_audio'],check=True,env=env)
        good=[]
        for f in Path(td).glob('*.wav'):
            if sf.info(f).duration>.25: good.append(f)
        if len(good)!=1: raise RuntimeError(f'Expected one valid WAV, found {len(good)}. Check CLI/model compatibility and logs.')
        shutil.copyfile(good[0],dest)
    return dest

def main():
    p=argparse.ArgumentParser();p.add_argument('--ref-audio',type=Path,required=True);p.add_argument('--ref-text-file',type=Path,required=True);p.add_argument('--text',required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--lang',default='Chinese');p.add_argument('--offline',action='store_true');a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    print(clone(a.text,a.ref_audio,a.ref_text_file.read_text(encoding='utf-8').strip(),a.out,a.lang,offline=a.offline))
if __name__=='__main__': main()
