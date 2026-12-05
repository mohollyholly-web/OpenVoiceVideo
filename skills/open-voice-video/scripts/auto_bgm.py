#!/usr/bin/env python3
"""Experimental Commons discovery. License metadata is a filter, not a legal guarantee."""
import html, json, random, re, urllib.parse, urllib.request, shutil, hashlib
from pathlib import Path
API='https://commons.wikimedia.org/w/api.php'
LICENSES={'CC BY 2.0','CC BY 2.5','CC BY 3.0','CC BY 4.0','CC0','CC0 1.0','Public domain'}
QUERIES=['instrumental acoustic guitar filetype:audio','instrumental light jazz filetype:audio','instrumental ukulele filetype:audio','Kevin MacLeod acoustic instrumental filetype:audio']
def request(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'OpenVoiceVideo/0.1 (personal open-source video workflow; Wikimedia Commons API)'}),timeout=25)
def clean(meta,k): return html.unescape(re.sub(r'<[^>]*>','',meta.get(k,{}).get('value',''))).strip()
def candidates(data):
    for p in data.get('query',{}).get('pages',[]):
        for info in p.get('imageinfo',[]):
            m=info.get('extmetadata',{}); lic=clean(m,'LicenseShortName'); artist=clean(m,'Artist'); url=info.get('url',''); source=info.get('descriptionurl',''); license_url=clean(m,'LicenseUrl')
            if lic not in LICENSES or not artist or not source or not info.get('mime','').startswith('audio/'): continue
            if lic.startswith('CC') and not license_url: continue
            if urllib.parse.urlparse(url).hostname!='upload.wikimedia.org' or urllib.parse.urlparse(url).scheme!='https': continue
            if info.get('size',0)>25_000_000: continue
            yield dict(title=p['title'],author=artist,license=lic,license_url=license_url,url=url,source=source,changes='Trimmed or looped, faded, attenuated and mixed with narration.')
def select(cache):
    cache=Path(cache);cache.mkdir(parents=True,exist_ok=True);tracks=[]
    queries=QUERIES[:];random.shuffle(queries)
    for q in queries:
        params=dict(action='query',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=25,prop='imageinfo',iiprop='url|mime|size|extmetadata',format='json',formatversion=2)
        try:
            with request(API+'?'+urllib.parse.urlencode(params)) as r: tracks.extend(candidates(json.load(r)))
        except Exception as e: print('Music discovery:',e)
        if tracks: break
    random.shuffle(tracks)
    last=cache/'last.txt';previous=last.read_text().strip() if last.exists() else ''
    tracks.sort(key=lambda t:t['url']==previous)
    for t in tracks:
        key=hashlib.sha256(t['url'].encode()).hexdigest()[:24]; suffix=Path(urllib.parse.urlparse(t['url']).path).suffix.lower()
        path=cache/(key+(suffix if suffix in {'.ogg','.oga','.opus','.mp3','.wav','.flac','.webm','.m4a'} else '.audio'))
        try:
            if not path.exists():
                with request(t['url']) as r:
                    content=r.read(25_000_001)
                if not content or len(content)>25_000_000: continue
                path.write_bytes(content)
            (cache/(key+'.json')).write_text(json.dumps(dict(t,file=path.name),ensure_ascii=False,indent=2),encoding='utf-8');last.write_text(t['url']);return path,t
        except Exception as e: print('Music download:',e)
    records=list(cache.glob('*.json'));random.shuffle(records)
    records.sort(key=lambda p:previous in p.read_text(encoding='utf-8'))
    for p in records:
        try:
            t=json.loads(p.read_text(encoding='utf-8'));path=cache/Path(t['file']).name
            if path.is_file() and t['license'] in LICENSES and t.get('author') and t.get('source'):
                last.write_text(t['url']);return path,t
        except (OSError,ValueError,KeyError): continue
    raise RuntimeError('No eligible music available. Use an authorized local track or explicitly choose --bgm none.')
