"""Decode lab materials with bounded text extraction in the media environment."""
import importlib.util,json,sys
from pathlib import Path
LIMIT=16000

def document(path,limit=LIMIT):
    if path.suffix.lower()=='.pdf':
        import pymupdf
        chunks=[];size=0;truncated=False
        with pymupdf.open(path) as doc:
            for i,page in enumerate(doc):
                text=('\n' if chunks else '')+page.get_text();remaining=limit-size
                chunks.append(text[:remaining]);size+=len(chunks[-1])
                if size>=limit:
                    truncated=len(text)>remaining or i+1<len(doc);break
        text=''.join(chunks)
        limitation='Extracted PDF text only; embedded images and scanned pages may require separate image files.'
    else:
        with path.open(encoding='utf-8',errors='replace') as stream:text=stream.read(limit+1)
        truncated=len(text)>limit;text=text[:limit]
        limitation='User-supplied UTF-8 text; claims are unverified.'
    if truncated:limitation+=' Only the first '+str(limit)+' characters were extracted; review the original for remaining content.'
    return text,limitation

def prepare(job,output):
    out=[];media=None
    for asset in job['assets']:
        path=Path(asset['path'])
        if path.suffix.lower() in ('.png','.jpg','.jpeg','.webp','.mp4','.mov','.webm'):
            if media is None:
                spec=importlib.util.spec_from_file_location('ad_media',Path(__file__).with_name('run_ad_lab.py'));media=importlib.util.module_from_spec(spec);spec.loader.exec_module(media)
            text,limitation=media.describe(asset)
        else:text,limitation=document(path)
        if not text.strip():raise ValueError('No readable content in '+asset['name'])
        out.append({'name':asset['name'],'text':text[:LIMIT],'limitation':limitation})
    output.write_text(json.dumps(out,ensure_ascii=False))

if __name__=='__main__':prepare(json.loads(Path(sys.argv[1]).read_text()),Path(sys.argv[2]))
