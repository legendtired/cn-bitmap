"""Validate the added Apple II entry and run the unchanged previous release audit."""
import base64, hashlib, json, shutil, subprocess, sys, tempfile, zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MANIFEST='data/release-apple2-super-chinese.json'
ID='apple2_super_chinese_a_15x14'
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    m=json.loads((ROOT/MANIFEST).read_text())
    c=json.loads((ROOT/'data/catalog.json').read_text())
    batches=json.loads((ROOT/'data/collection-history.json').read_text())['batches']
    assert len(c)==274 and c[-1]['id']==ID and c[-1]['priority']==0
    assert batches[-1]=={'sourceManifest':Path(MANIFEST).name,'ids':[ID]}
    assert all(r['id']!='apple2_super_chinese_b_15x16' for r in c)
    r=c[-1]
    assert sha((ROOT/r['specimen']).read_bytes())==r['specimenSha256']
    assert (r['width'],r['height'],r['asciiOrigin'],r['text'])==(15,14,'absent','视野无限广，窗外有蓝天。')
    assert (ROOT/'fonts'/f'{ID}.html').exists()
    patch=json.loads(zlib.decompress(base64.b64decode(m['reversePatchZlib'],validate=True)))
    assert set(m['beforeSha256'])==set(m['afterSha256'])==set(patch)
    for name,h in {**m['afterSha256'],**m['addedSha256']}.items():
        assert sha((ROOT/name).read_bytes())==h,name
    for test in ('navigation','seo','assets','public_links','workspace','controls','html','mobile-header'):
        subprocess.run([sys.executable,f'tests/{test}.test.py'],cwd=ROOT,check=True)
    with tempfile.TemporaryDirectory(prefix='cn-bitmap-before-apple2-') as tmp:
        before=Path(tmp)
        new=set(m['addedSha256'])|{MANIFEST}
        for p in ROOT.rglob('*'):
            name=p.relative_to(ROOT)
            if not p.is_file() or set(name.parts)&{'.git','__pycache__'} or str(name) in new:
                continue
            assert not p.is_symlink(),name
            dest=before/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            if str(name) in patch:
                lines=p.read_text().splitlines(keepends=True)
                for start,stop,old in reversed(patch[str(name)]):
                    lines[start:stop]=old
                raw=''.join(lines).encode()
                assert sha(raw)==m['beforeSha256'][str(name)],name
                dest.write_bytes(raw)
            else: shutil.copyfile(p,dest)
        assert json.loads((before/'data/catalog.json').read_text())==c[:-1]
        assert json.loads((before/'data/collection-history.json').read_text())['batches']==batches[:-1]
        subprocess.run([sys.executable,'scripts/workspace.py','check'],cwd=before,check=True)
    print('Apple II 15×14 added; previous rows, assets, recommendation order and audits preserved.',flush=True)
if __name__=='__main__':main()
