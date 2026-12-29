#!/usr/bin/env python3
"""Validate only the explicitly selected HZK research export files. No network."""
import json,hashlib,re
from pathlib import Path
R=Path(__file__).resolve().parents[1]
MANIFEST=R/'data/hzk-download-manifest.json'
IDS={'hzk_'+s.lower():s for s in ('HZK12','HZK14','HZK16','HZK16S','HZK16F','HZK24F','HZK24H','HZK24K','HZK24S')}
IDS['tomzbj_hzk11us']='HZK11US'
def approved_paths():
    m=json.loads(MANIFEST.read_text())
    assert set(m)==set(IDS),set(m)
    paths={}
    for id,name in IDS.items():
        a=m[id];mode='source-slot' if name=='HZK16F' else 'han-only' if name=='HZK11US' else 'unicode'
        path='assets/hzk-bdf/'+name+('.source-slots.bdf' if mode=='source-slot' else '.bdf')
        assert a['file']==path and a['mode']==mode and re.fullmatch('[a-f0-9]{64}',a['sourceSha256'])
        f=R/path
        assert f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(R)
        b=f.read_bytes()
        assert len(b)==a['bytes'] and hashlib.sha256(b).hexdigest()==a['sha256']
        paths[path]=a
    return paths
if __name__=='__main__':
    paths=approved_paths()
    catalog=json.loads((R/'data/catalog.json').read_text());m=json.loads(MANIFEST.read_text())
    assert len(catalog)==281
    assert {r['id']:r['researchDownload'] for r in catalog if 'researchDownload' in r}==m
    for r in catalog:
        html=(R/'fonts'/f"{r['id']}.html").read_text()
        if r['id'] in m:
            a=m[r['id']];assert html.count('data-action="research-bdf"')==1
            assert '../'+a['file'] in html and 'BDF 下载' in html
        else:assert 'data-action="research-bdf"' not in html
    actual={str(f.relative_to(R)) for f in (R/'assets').rglob('*.bdf')}
    assert actual==set(paths),(actual,set(paths))
    for path,a in paths.items():
        data=(R/path).read_text('ascii')
        count=int(re.search(r'^CHARS (\d+)$',data,re.M).group(1))
        expect=8368 if a['mode']=='source-slot' else 6763 if a['mode']=='han-only' else 7439 if path.endswith('/HZK16.bdf') else 7445
        assert count==expect==a['glyphCount']==len(re.findall(r'^STARTCHAR ',data,re.M))
        assert data.startswith('STARTFONT 2.1\n') and data.endswith('ENDFONT\n')
        enc=list(map(int,re.findall(r'^ENCODING (\d+)$',data,re.M)))
        assert len(enc)==len(set(enc))==expect
        if a['mode']=='unicode':assert 0x30FB in enc and 0x2015 in enc and 0x3000 in enc and not any(0x20<=v<=0x7E for v in enc)
        if a['mode']=='source-slot':assert enc==list(range(8368)) and 'CHARSET_REGISTRY "SOURCE.SLOT"' in data
        if a['mode']=='han-only':assert all(0x4e00<=v<=0x9fff for v in enc)
        print(path,count,a['sha256'][:12])
    print('Only 10 manifest-bound HZK BDF files; all details and counts verified.')
