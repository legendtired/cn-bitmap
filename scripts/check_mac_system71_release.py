"""Verify the Macintosh intake and restore the precise previous audit snapshot."""
import base64,hashlib,json,shutil,subprocess,sys,tempfile,zlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
manifest='data/release-mac-system71.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path):return json.loads((R/path).read_text())
m=read(manifest); cat=read('data/catalog.json')
assert len(cat)==279 and [x['id'] for x in cat[-5:]]==m['addedIds']
assert read('data/collection-history.json')['batches'][-1]=={'sourceManifest':Path(manifest).name,'ids':m['addedIds']}
assert sum(bool(row.get('priority',0)) for row in cat)==20
for name,digest in {**m['afterSha256'],**m['addedSha256']}.items():
 assert sha((R/name).read_bytes())==digest,name
for x in cat[-5:]:
 assert x['width']==x['height'] in (16,24) and x['asciiOrigin']=='absent' and not x['missing']
 assert x['nativeEvidence']['gb2312Han']==6763
 assert (R/x['specimen']).exists() and sha((R/x['specimen']).read_bytes())==x['specimenSha256']
 assert (R/'fonts'/f'{x["id"]}.html').is_file()
assert not any(p.suffix.lower() in ('.bdf','.ttf','.img','.bin','.zip') for p in (R/'assets').rglob('*') if p.is_file())
for n in ('navigation','seo','assets','public_links','workspace','controls','html','mobile-header'):
 subprocess.run([sys.executable,f'tests/{n}.test.py'],cwd=R,check=True)
patch=json.loads(zlib.decompress(base64.b64decode(m['reversePatchZlib'],validate=True)))
assert set(m['beforeSha256'])==set(m['afterSha256'])==set(patch)
with tempfile.TemporaryDirectory(prefix='cn-bitmap-before-mac71-') as temp:
 T=Path(temp)
 added=set(m['addedSha256'])|{manifest}
 for p in R.rglob('*'):
  name=p.relative_to(R)
  if not p.is_file() or set(name.parts)&{'.git','__pycache__','.pages-public','local-research'} or str(name) in added:continue
  assert not p.is_symlink(),name
  dest=T/name;dest.parent.mkdir(parents=True,exist_ok=True)
  if str(name) in patch:
   lines=p.read_text().splitlines(keepends=True)
   for start,stop,old in reversed(patch[str(name)]):lines[start:stop]=old
   raw=''.join(lines).encode();assert sha(raw)==m['beforeSha256'][str(name)],name
   dest.write_bytes(raw)
  else:shutil.copyfile(p,dest)
 subprocess.run([sys.executable,'scripts/workspace.py','check'],cwd=T,check=True)
print('Macintosh 7.1 intake: five native samples; previous releases pass on the exact reconstructed snapshot.')
