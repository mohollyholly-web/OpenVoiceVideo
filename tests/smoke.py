"""Offline synthetic-audio end-to-end smoke test; does not test voice cloning or internet retrieval."""
import json, pathlib, subprocess, sys, tempfile
import numpy as np, soundfile as sf
ROOT=pathlib.Path(__file__).resolve().parents[1];S=ROOT/'skills/open-voice-video/scripts'
sys.path.insert(0,str(S));from auto_bgm import candidates
sample={'query':{'pages':[{'title':'File:synthetic.ogg','imageinfo':[{'url':'https://upload.wikimedia.org/a.ogg','descriptionurl':'https://commons.wikimedia.org/wiki/File:synthetic.ogg','mime':'audio/ogg','size':30,'extmetadata':{'Artist':{'value':'Example'},'LicenseShortName':{'value':'CC BY 4.0'},'LicenseUrl':{'value':'https://creativecommons.org/licenses/by/4.0/'}}}]}]}}
assert len(list(candidates(sample)))==1
sample['query']['pages'][0]['imageinfo'][0]['extmetadata']['LicenseShortName']['value']='CC BY-NC 4.0'
assert not list(candidates(sample))
with tempfile.TemporaryDirectory() as td:
    t=pathlib.Path(td);a=t/'audio';a.mkdir();sr=24000;x=np.arange(sr)/sr
    for i in range(1,4):sf.write(a/f'{i:03}.wav',.14*np.sin(2*np.pi*220*x),sr)
    bg=t/'bg.wav';sf.write(bg,.12*np.sin(2*np.pi*440*x),sr)
    credit=t/'credit.json';credit.write_text(json.dumps({'title':'Synthetic tone','author':'test','license':'test fixture','source':'generated locally'}))
    for name,extras in [('dry',[]),('mixed',['--bgm-file',str(bg),'--credit-file',str(credit)])]:
        out=t/name
        subprocess.run([sys.executable,str(S/'render_video.py'),'--project',str(ROOT/'examples/project.json'),'--audio-dir',str(a),'--out',str(out),*extras],check=True)
        assert (out/'video.mp4').stat().st_size>1000
        assert (out/'captions.srt').read_text().count(' --> ')==3
        assert (out/'music-credit.json').exists()==bool(extras)
        probe=subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out/'video.mp4')],text=True);p=json.loads(probe);v=next(s for s in p['streams'] if s['codec_type']=='video');assert (v['width'],v['height'])==(1080,1920);assert any(s['codec_type']=='audio' for s in p['streams']);assert abs(float(p['format']['duration'])-sf.info(out/'narration.wav').duration)<.15
print('PASS: license fixture, no-music render, local-music mix, 1080x1920 streams, captions and duration.')
