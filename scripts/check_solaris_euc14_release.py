"""Verify the user-approved restoration of Solaris EUC 14 and exact prior release."""
import base64,hashlib,json,shutil,subprocess,sys,tempfile,zlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
manifest='data/release-solaris-euc14-20261228.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path):return json.loads((R/path).read_text())
m=read(manifest); cat=read('data/catalog.json')
assert len(cat)==281 and [cat[-1]['id']]==m['addedIds']==['sun_gb2312_song_14']
assert read('data/collection-history.json')['batches'][-1]=={'sourceManifest':Path(manifest).name,'ids':m['addedIds']}
assert sum(bool(row.get('priority',0)) for row in cat)==20
for name,digest in {**m['afterSha256'],**m['addedSha256']}.items():
 assert sha((R/name).read_bytes())==digest,name
r=cat[-1];assert (r['width'],r['height'],r['designHeight'],r['heightBasis'])==(14,16,14,'han-ink-grid')
assert r['asciiOrigin']=='absent' and not r['hanMissing'] and r['nativeEvidence']['sourceGlyphs']==7445
assert r['nativeEvidence']['source_sha256']=='523f94245fa2fcf72d82feebaadc2cc3dbe6223191ed3387253a57da136399a0'
assert r['specimenSha256']==sha((R/r['specimen']).read_bytes()) and (R/'fonts/sun_gb2312_song_14.html').is_file()
ids={x['id'] for x in cat};assert 'sun_gb2312_song_12' not in ids and 'sun_gb2312_song_20' not in ids
c=read('data/curation.json');assert 'sun_gb2312_song_14' not in c['removedIds'] and set(c['postSolarisGb2312RemovedIds'])=={'sun_gb2312_song_12','sun_gb2312_song_20'}
assert not any(p.suffix.lower() in ('.bdf','.ttf','.pcf','.img','.bin','.zip') for p in (R/'assets').rglob('*') if p.is_file())
for n in ('navigation','seo','assets','public_links','workspace','controls','html','mobile-header'):
 subprocess.run([sys.executable,f'tests/{n}.test.py'],cwd=R,check=True)
patch=json.loads(zlib.decompress(base64.b64decode(m['reversePatchZlib'],validate=True)))
assert set(m['beforeSha256'])==set(m['afterSha256'])==set(patch)
with tempfile.TemporaryDirectory(prefix='cn-bitmap-before-solaris-euc14-') as temp:
 T=Path(temp); added=set(m['addedSha256'])|{manifest}
 for p in R.rglob('*'):
  name=p.relative_to(R)
  if not p.is_file() or set(name.parts)&{'.git','__pycache__','.pages-public','local-research'} or str(name) in added:continue
  assert not p.is_symlink(),name
  dest=T/name;dest.parent.mkdir(parents=True,exist_ok=True)
  if str(name) in patch:
   lines=p.read_text().splitlines(keepends=True)
   for start,stop,old in reversed(patch[str(name)]):lines[start:stop]=old
   raw=''.join(lines).encode();assert sha(raw)==m['beforeSha256'][str(name)],name;dest.write_bytes(raw)
  else:shutil.copyfile(p,dest)
 subprocess.run([sys.executable,'scripts/workspace.py','check'],cwd=T,check=True)
print('Solaris EUC 14 restoration: one native sample, only 14 restored, HZK16/24 provenance updated; exact prior release checks pass.')
