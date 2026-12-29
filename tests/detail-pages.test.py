"""All specimen detail pages are reader-facing, with research metadata collapsed."""
from pathlib import Path
from html.parser import HTMLParser
import json,re
R=Path(__file__).resolve().parents[1]
rows=json.loads((R/'data/catalog.json').read_text())
class Page(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True);self.details=0;self.inmain=False;self.default=[];self.folded=[];self.labels=[];self.fold_count=0
 def handle_starttag(self,tag,attrs):
  if tag=='main':self.inmain=True
  if tag=='details':
   assert 'open' not in dict(attrs),'technical panel open by default'
   self.details+=1;self.fold_count+=1
 def handle_endtag(self,tag):
  if tag=='main':self.inmain=False
  if tag=='details':self.details-=1
 def handle_data(self,text):
  if self.inmain and text.strip():(self.folded if self.details else self.default).append(text)
internal=re.compile(r'按用户(?:要求|选择|新决定)|用户明确|用户自有|现行私库|冻结基线|冻结快照|本次修订|工作区|不新增家族计数|本轮比较|已撤下|按我要求|按你的')
for r in rows:
 f=R/'fonts'/f"{r['id']}.html";h=f.read_text();p=Page();p.feed(h)
 default=' '.join(p.default);folded=' '.join(p.folded)
 assert '字库简介' in default and '来源与获取' in default
 assert '详细技术资料' in h and p.fold_count>=1
 assert r['publicBrief'] in default,(r['id'],r['publicBrief'])
 assert not internal.search(default+' '+folded),(r['id'],internal.search(default+' '+folded).group())
 assert not re.search(r'\b(?:sourceGlyphs|fontAscent|fontDescent|source_sha256|storageCell)\s*[：:]',default+' '+folded),r['id']
 assert len(default)<950,(r['id'],len(default))
 assert ('data-action="research-bdf"' in h)==bool(r.get('researchDownload'))
print('All 281 details: concise public intro, prominent acquisition, folded technical fields, no internal workflow phrases.')
