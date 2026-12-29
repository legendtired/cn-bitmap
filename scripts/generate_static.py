#!/usr/bin/env python3
"""Build crawler-readable pages from catalog.json. Requires Python 3 and Node.js; no network."""
from pathlib import Path
import hashlib,json,re,html,subprocess,sys
from html.parser import HTMLParser
from urllib.parse import quote,urlsplit
ROOT=Path(__file__).resolve().parents[1]
BASE='https://fonts.resmx.com/'
E=lambda v:html.escape(str(v),quote=True)
REFERENCE_WARNING='资料图不代表原生字号，不能按像素尺寸比较'
REFERENCE_COVERAGE='资料图不作逐字覆盖验证'
VARIABLE_GRID_NOTE='设计 em 仅表示设计坐标尺度，不等于固定字符框；实际边界和进位以各字形为准。'
VARIABLE_GRID_WARNING='变宽设计无统一字符框；仅按原始像素整数倍显示，不将字形硬规整到同一网格。'
def is_reference(r):return r.get('sampleKind')=='reference'
def is_variable_grid(r):return not is_reference(r) and r.get('variableGrid') is True
def known_size(value):return isinstance(value,(int,float)) and not isinstance(value,bool) and value>0
def variable_grid_label(r):return '不定字框'+(f" · em {r['designEmGrid']} 格" if known_size(r.get('designEmGrid')) else '')
def dimensions(r):return f"{r['designHeight']}px字面 · 存储 {r['cellWidth']}×{r['cellHeight']}" if r.get('heightBasis')=='han-ink-grid' else f"设计字高 {r['designHeight']}px" if r.get('heightBasis')=='han-design-grid' else variable_grid_label(r) if is_variable_grid(r) else f"{r['width']}×{r['height']}" if known_size(r.get('width')) and known_size(r.get('height')) else '未核定'
def cell_dimensions(r):
 if is_variable_grid(r):return None
 width=r.get('cellWidth') if r.get('cellWidth') is not None else r.get('width')
 height=r.get('cellHeight') if r.get('cellHeight') is not None else r.get('height')
 return f'{width}×{height} px' if known_size(width) and known_size(height) else None
def reference_label(r):return '原始资料图 · '+(r.get('referenceType') or '参考资料')
def fmt(v):
 if isinstance(v,list):return '、'.join(map(fmt,v))
 if isinstance(v,dict):return '；'.join(f'{k}：{fmt(x)}' for k,x in v.items())
 return str(v) if v is not None else ''
def safe(u):return isinstance(u,str) and urlsplit(u).scheme in ('http','https')
def link(u,label):return f'<a href="{E(u)}" target="_blank" rel="noopener noreferrer">{E(label)}</a>' if safe(u) else E(label)
def missing(r):
 if is_reference(r):return ''
 parts=[]
 for key,label in [('hanMissing','中文缺字'),('asciiMissing','拉丁字符／符号缺字')]:
  if r.get(key):parts.append(label+'：'+'、'.join('空格' if c==' ' else c for c in r[key]))
 if r.get('renderOmitted'):parts.append('未绘制（原字体有字形）：'+'、'.join(r['renderOmitted']))
 if not parts:return ''
 tail='拉丁字符行全部缺失，样图省略该空白行；不借用其他字体补齐。' if 'ascii' in r.get('omittedEmptyLines',[]) else '对应位置留空，不借用其他字体补齐。'
 return '；'.join(parts)+'。'+tail
def picture(r,scale=1,prefix='',linked=False):
 reference=is_reference(r)
 if reference:scale=1
 label=reference_label(r) if reference else r.get('text') or '实际点阵样张'
 image=f'<img class="specimen-image{" reference-image" if reference else ""}" src="{prefix}{E(r["specimen"])}" width="{r["specimenWidth"]*scale}" height="{r["specimenHeight"]*scale}" alt="{E(r["name"]+"："+label)}" loading="lazy" decoding="async">'
 return f'<a class="static-specimen-link" href="fonts/{E(r["id"])}.html" aria-label="查看{E(r["name"])}资料">{image}</a>' if linked else image
external='<svg class="icon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 17 17 7M7 7h10v10"/></svg>'
def article(r):
 if is_reference(r):
  size='字高未核定' if not known_size(r.get('height')) else '参考资料'
  return f'''<article class="specimen reference-specimen" data-row-id="{E(r['id'])}"><div class="specimen-header"><h2>{E(r['name'])}</h2><span class="specimen-meta">{size} · {E(fmt(r['scripts']))}</span><div class="row-actions"><a class="detail-button" href="fonts/{E(r['id'])}.html">详情{external}</a></div></div><div class="sample-panel reference-panel"><div class="sample-label">{E(reference_label(r))}</div><div class="image-scroll reference-scroll" tabindex="0" aria-label="{E(r['name'])}原始资料图，按可用宽度显示">{picture(r,linked=True)}</div></div><p class="sample-note reference-note">{E(r.get('referenceNote') or REFERENCE_WARNING)}</p></article>'''
 return f'''<article class="specimen{" variable-grid-specimen" if is_variable_grid(r) else ""}" data-row-id="{E(r['id'])}"><div class="specimen-header"><h2>{E(r['name'])}</h2><span class="specimen-meta">{E(dimensions(r))} · {E(fmt(r['scripts']))}</span><div class="row-actions"><a class="detail-button" href="fonts/{E(r['id'])}.html">详情{external}</a></div></div><div class="sample-panel"><div class="sample-enlarged"><div class="sample-label">放大观察 · 3×</div><div class="image-scroll" tabindex="0">{picture(r,3,linked=True)}</div></div><div class="sample-native"><div class="sample-label">{'设计格点 · 1×' if r.get('gridReconstruction') else '原尺寸 · 1×'}</div><div class="image-scroll" tabindex="0">{picture(r,linked=True)}</div></div></div>{'<p class="sample-note variable-grid-note">'+VARIABLE_GRID_NOTE+'</p>' if is_variable_grid(r) else ''}{'<p class="sample-note">'+E(r['sampleLabel'])+'</p>' if r.get('sampleLabel') else ''}{'<p class="missing-hint">'+E(missing(r))+'</p>' if missing(r) else ''}</article>'''
def meta(title,desc,url,kind='website'):
 return f'''<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(url)}">
<meta property="og:type" content="{kind}"><meta property="og:locale" content="zh_CN"><meta property="og:site_name" content="中文点阵字样"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{E(url)}"><meta property="og:image" content="{BASE}assets/share.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="中文点阵字样：实际点阵字标与样文字形">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{BASE}assets/share.png">'''
def dlrow(label,value,raw=False):return '' if value is None or value=='' else f'<dt>{E(label)}</dt><dd>{value if raw else E(fmt(value))}</dd>'
def download_block(r):
 d=r.get('researchDownload')
 if not d or not re.fullmatch(r'assets/hzk-bdf/HZK(?:11US|12|14|16|16S|16F|24[SFHK])(?:\.source-slots)?\.bdf',d['file']):return ''
 filename=Path(d['file']).name
 unit='个原始槽位' if d['mode']=='source-slot' else '个字形'
 return '<details class="research-download"><summary class="research-download-toggle">BDF 下载</summary><div class="research-download-body"><p>'+E(f"{d['glyphCount']:,} {unit} · {d['bytes']/1024/1024:.2f} MiB")+'</p><p>'+E(d['scope'])+'</p><p class="acquisition-notice">'+E(d['notice'])+'</p><div class="acquisition-actions"><a class="acquisition-button" href="../'+E(d['file'])+'" download="'+E(filename)+'" data-action="research-bdf">下载 BDF 文件</a></div></div></details>'
EVIDENCE_FIELDS={'method':'提取方式','bitmap_tables':'内嵌位图表','native_ppem':'原生像素尺寸','sourcePixelSize':'原始像素字号','storageCell':'原始存储字框','effectiveCell':'有效字框','effectiveHanGrid':'有效汉字字面','fontAscent':'字体上行高度','fontDescent':'字体下行高度','sourceGlyphs':'原始字形数','unicodeMapped':'Unicode 映射数','mappedUnicode':'Unicode 映射数','basicHan':'基本汉字数','gb2312Han':'GB2312 汉字数','big5Han':'Big5 汉字数','printableAscii':'可打印 ASCII 字符数','bitsPerPixel':'每像素位数','bitDepth':'位深','sourceBytes':'源文件字节数','actualEncoding':'原始字符编码','runtimeAdvance':'字进','runtimeBaseline':'基线','source_version':'来源版本','firmwareVersion':'固件版本','fontVersion':'字体版本','source_sha256':'源文件 SHA-256','sourceSha256':'源文件 SHA-256'}
def details(r):
 intro='<section class="source-section detail-section"><h2>字库简介</h2><p class="detail-description">'+E(r['publicBrief'])+'</p>'
 fields=[('字号 / 字框',cell_dimensions(r) if not is_reference(r) else '原始资料图'),('有效字面',f"{r['designHeight']}px" if r.get('heightBasis') in ('han-ink-grid','han-design-grid') else None),('字符范围',r['scripts']),('字符覆盖',r.get('publicCoverage')),('风格',r['styles']),('用途',r['uses'])]
 intro+='<dl class="detail-list compact-details">'+''.join(dlrow(k,v) for k,v in fields if v)+'</dl></section>'
 guide=r.get('acquisitionGuide',{})
 acquisition='<section class="source-section detail-section acquisition-section"><h2>来源与获取</h2>'+download_block(r)
 if r.get('sourceUrl'):acquisition+='<p class="detail-source">'+link(r['sourceUrl'],r.get('sourceLabel') or '查看原始来源')+'</p>'
 elif r.get('sourceLabel'):acquisition+='<p class="detail-source">'+E(r['sourceLabel'])+'</p>'
 if r.get('licenseStatus'):acquisition+='<p class="acquisition-notice">许可：'+E(r['licenseStatus'])+'</p>'
 actions=[];seen=set()
 for item in guide.get('links',[]):
  if not safe(item.get('url')) or item['url'] in seen or item['url']==r.get('sourceUrl'):continue
  seen.add(item['url'])
  action=item.get('action') if item.get('action') in ('font','trial','contact','method','reference','source','license') else 'source'
  secondary=' acquisition-button-secondary' if action in ('reference','source') or actions or r.get('researchDownload') else ''
  actions.append('<a class="acquisition-button'+secondary+'" data-action="'+action+'" href="'+E(item['url'])+'" target="_blank" rel="noopener noreferrer">'+E(item.get('label') or '查看来源')+external+'</a>')
 if actions:acquisition+='<div class="acquisition-actions">'+''.join(actions)+'</div>'
 steps=guide.get('steps',[])
 if guide.get('notice') or steps:
  acquisition+='<details class="detail-fold acquisition-help"><summary>获取说明</summary><div class="detail-fold-content">'+''.join('<p>'+E(s)+'</p>' for s in steps)+(('<p>'+E(guide['notice'])+'</p>') if guide.get('notice') else '')+'</div></details>'
 acquisition+='</section>'
 technical='<details class="detail-fold technical-details"><summary>详细技术资料</summary><div class="detail-fold-content"><dl class="detail-list">'
 fields=[('字形来源',r['provenance']),('覆盖范围',r.get('coverage') if r.get('coverage')!=r.get('publicCoverage') else None),('原始字面',f"{r['inkWidth']}×{r['inkHeight']} px" if r.get('inkWidth') and r.get('inkHeight') else None),('样张排版',r.get('layoutNote')),('样张补充',r.get('sampleLabel') if r.get('sampleLabel')!=r.get('layoutNote') else None),('缺字详情',missing(r) or None),('许可详情',r.get('licenseNote')),('版本与字形关系',r.get('notes')),('资料核验边界',r.get('referenceNote')),('未绘制字形',r.get('renderOmissionNote'))]
 seen=set()
 for k,v in fields:
  if v and v not in seen and v!=r.get('publicBrief'):
   seen.add(v);technical+=dlrow(k,v)
 ev=r.get('nativeEvidence')
 if isinstance(ev,dict):
  if ev.get('summary') and ev['summary'] not in seen:technical+=dlrow('核验方法',ev['summary'])
  used=set()
  for k,label in EVIDENCE_FIELDS.items():
   v=ev.get(k)
   if v is not None and not isinstance(v,dict) and label not in used:
    technical+=dlrow(label,v);used.add(label)
  if safe(ev.get('sourceUrl')) and ev['sourceUrl']!=r.get('sourceUrl'):technical+=dlrow('核验来源',link(ev['sourceUrl'],'查看资料'),True)
 elif ev:technical+=dlrow('核验方法',ev)
 technical+='</dl>'
 for s in r.get('relatedSources',[]):
  technical+='<section class="related-source"><h3>'+E(s['name'])+'</h3>'+''.join('<p>'+E(s[k])+'</p>' for k in ['version','comparison','coverageNote','provenance','licenseNote'] if s.get(k))+link(s.get('sourceUrl'),'查看相关来源')+'</section>'
 technical+='<p class="license-note">'+link('https://github.com/legendtired/cn-bitmap/blob/main/data/catalog.json','查看完整结构化资料')+'</p></div></details>'
 return intro+acquisition+technical
def page_description(r):
 if r.get('heightBasis')=='han-ink-grid':
  tail='实物提取样张、来源边界与联系试用说明。' if r.get('sourceType')=='physical-extraction' else '原生位图样张、来源、编码与许可边界。'
  return f"{r['name']}：有效中文字面{r['designHeight']}点，原存储{r['cellWidth']}×{r['cellHeight']}字框与空白完整保留；{tail}"
 if r.get('heightBasis')=='han-design-grid':return f"{r['name']}：汉字设计格高 {r['designHeight']}px，原设计格点还原，不是内嵌位图或固定字符框；含原字体来源、排版与授权说明。"
 if is_reference(r):
  return f"{r['name']}资料：{r.get('referenceType') or '参考资料'}，展示原始资料图、来源与许可线索。{REFERENCE_WARNING}；{REFERENCE_COVERAGE}。"
 if is_variable_grid(r):
  return f"{r['name']}字样资料：{variable_grid_label(r)}，真实格点 PNG 预览、字符覆盖、来源与许可线索。{VARIABLE_GRID_NOTE}"
 return f"{r['name']}字样资料：{r['width']}×{r['height']} 原生尺寸、实际 PNG 预览、字符覆盖、来源与许可线索。"+((r.get('sampleLabel') or '来源限定设备 OSD 样张')+'。' if r['sampleKind']=='osd' else '缺字及核验边界按条目记录。')
def preview(r):
 if is_reference(r):
  return f'''<section class="document-preview reference-preview" aria-label="原始资料图"><p class="sample-label">{E(reference_label(r))}</p><div class="image-scroll reference-scroll" tabindex="0">{picture(r,1,'../')}</div><p class="reference-warning">{REFERENCE_WARNING}。</p></section>'''
 return f'''<section class="document-preview" aria-label="实际点阵字样"><p class="sample-label">放大观察 · 3×</p><div class="image-scroll" tabindex="0">{picture(r,3,'../')}</div><p class="sample-label native-label">{'设计格点 · 1×' if r.get('gridReconstruction') else '原尺寸 · 1×'}</p><div class="image-scroll" tabindex="0">{picture(r,1,'../')}</div>{'<p class="sample-note variable-grid-note">'+VARIABLE_GRID_WARNING+'</p>' if is_variable_grid(r) else ''}{'<p class="missing-hint">'+E(r['publicLimit'])+'</p>' if r.get('publicLimit') else ''}</section>'''
def font_page(r):
 title=r['name']+'｜中文点阵字样'
 url=BASE+'fonts/'+quote(r['id'])+'.html'
 intro=' · '.join(filter(None,[('字高未核定' if not known_size(r.get('height')) else '参考资料') if is_reference(r) else dimensions(r),fmt(r['scripts'])]))
 return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{meta(title,page_description(r),url,'article')}<link rel="stylesheet" href="../styles.css"></head><body class="font-page"><header class="site-header"><a class="wordmark" href="../index.html" aria-label="中文点阵字样首页"><img src="../assets/wordmark.png" width="192" height="48" alt="中文点阵字样"></a><a class="back-link" href="../index.html">返回全部字样</a></header><main class="font-document"><p class="document-eyebrow">字样资料 / {E(r['family'])}</p><h1>{E(r['name'])}</h1><p class="document-intro">{E(intro)}</p>{preview(r)}{details(r)}<p class="license-note">字体使用与再分发按原来源许可执行。</p><p class="document-bottom"><a href="../index.html">返回目录，筛选与对比更多字样</a></p></main><footer class="font-page-footer">中文点阵字样 · 收集、展示与研究</footer></body></html>'''

MANAGED_SCRIPTS=('data/catalog.js','data/collection-history.js','app.js')
def version_scripts(document,assets):
 # Parse actual script tags (not comments), then replace only their src values.
 class Scripts(HTMLParser):
  def handle_starttag(self,tag,attrs):
   if tag=='script':tags.append((self.getpos(),self.get_starttag_text(),dict(attrs).get('src')))
 tags=[];parser=Scripts();parser.feed(document)
 lines=document.splitlines(keepends=True);replacements=[]
 for name in MANAGED_SCRIPTS:
  matches=[(position,tag,src) for position,tag,src in tags if src and urlsplit(src).path==name and not urlsplit(src).scheme and not urlsplit(src).netloc]
  if len(matches)!=1:raise SystemExit(f'Expected exactly one managed script src for {name}; found {len(matches)}')
  (line,column),tag,src=matches[0]
  pattern=re.compile(r'(\s+src\s*=\s*)(["\'])(.*?)\2',re.I|re.S)
  attributes=list(pattern.finditer(tag))
  if len(attributes)!=1 or html.unescape(attributes[0][3])!=src:raise SystemExit(f'Expected one quoted src attribute for {name}')
  match=attributes[0];start=sum(map(len,lines[:line-1]))+column
  version=hashlib.sha256(assets[name]).hexdigest()[:16]
  replacements.append((start+match.start(3),start+match.end(3),name+'?v='+version))
 for start,end,value in sorted(replacements,reverse=True):document=document[:start]+value+document[end:]
 return document

def main():
 rows=json.loads((ROOT/'data/catalog.json').read_text())
 assert len({r['id'] for r in rows})==len(rows)
 for r in rows:assert re.fullmatch(r'[A-Za-z0-9_-]+',r['id']),r['id']
 # Reuse the application's comparator so first paint and JS enhancement have identical order.
 ordered=json.loads(subprocess.check_output(['node','-e',"const a=require('./app.js');const r=require('./data/catalog.json');process.stdout.write(JSON.stringify(a.filterCatalog(r,{})));"],cwd=ROOT,text=True))
 # Validate all managed references before writing any generated output.
 assets={
  'data/catalog.js':('window.FONT_CATALOG = '+json.dumps(rows,ensure_ascii=False,indent=2)+';\n').encode('utf-8'),
  'data/collection-history.js':('window.FONT_COLLECTION_HISTORY = '+json.dumps(json.loads((ROOT/'data/collection-history.json').read_text()),ensure_ascii=False,indent=2)+';\n').encode('utf-8'),
  'app.js':(ROOT/'app.js').read_bytes(),
 }
 p=ROOT/'index.html';h=version_scripts(p.read_text(),assets)
 folder=ROOT/'fonts';folder.mkdir(exist_ok=True)
 expected={r['id']+'.html' for r in rows}
 # Generated directory only. Refuse silently deleting any unexpected file.
 extra={x.name for x in folder.glob('*.html')}-expected
 if extra:raise SystemExit('Unexpected generated pages; review before removal: '+str(sorted(extra)))
 for name in MANAGED_SCRIPTS[:2]:(ROOT/name).write_bytes(assets[name])
 for r in rows:(folder/(r['id']+'.html')).write_text(font_page(r))
 if '<!-- STATIC_CATALOG_START -->' not in h:h=h.replace('<div id="catalog" class="catalog"></div>','<div id="catalog" class="catalog"><!-- STATIC_CATALOG_START --><!-- STATIC_CATALOG_END --></div>')
 h=re.sub(r'<!-- STATIC_CATALOG_START -->.*?<!-- STATIC_CATALOG_END -->','<!-- STATIC_CATALOG_START -->\n'+'\n'.join(article(r) for r in ordered)+'\n<!-- STATIC_CATALOG_END -->',h,flags=re.S)
 h=re.sub(r'<title>.*?</title>','',h,flags=re.S);h=re.sub(r'<meta name="description"[^>]*>','',h)
 # Replace only this script's managed head block.
 h=re.sub(r'<!-- GENERATED_SEO_START -->.*?<!-- GENERATED_SEO_END -->','',h,flags=re.S)
 structured={'@context':'https://schema.org','@graph':[{'@type':'WebSite','@id':BASE+'#website','url':BASE,'name':'中文点阵字样','inLanguage':'zh-CN'},{'@type':'CollectionPage','@id':BASE+'#catalog','url':BASE,'name':'中文点阵字样目录','isPartOf':{'@id':BASE+'#website'},'description':'收集、展示与研究中文点阵字形的资料档案。','inLanguage':'zh-CN'}]}
 block=meta('中文点阵字样｜收集、展示与研究','收集、展示与研究中文点阵字形的资料档案。浏览实际字样，按字高与风格筛选，比较原生像素，查阅原始资料图，追溯字体来源、字符覆盖和核验记录。',BASE)+'<script type="application/ld+json">'+json.dumps(structured,ensure_ascii=False).replace('<','\\u003c')+'</script>'
 h=h.replace('</head>','<!-- GENERATED_SEO_START -->'+block+'<!-- GENERATED_SEO_END -->\n</head>')
 h=re.sub(r'(<span id="result-count"[^>]*>).*?(</span>)',r'\g<1>'+str(len(rows))+' 个字样'+r'\2',h,count=1)
 h=re.sub(r'\n{2,}', '\n', h)
 p.write_text(h)
 urls=[BASE]+[BASE+'fonts/'+quote(r['id'])+'.html' for r in rows]
 (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+E(u)+'</loc></url>\n' for u in urls)+'</urlset>\n')
 subprocess.run([sys.executable,str(ROOT/'scripts/update_summary.py')],cwd=ROOT,check=True)
 print(f'Generated index {len(rows)} rows, {len(rows)} font pages, {len(urls)} sitemap URLs; no invented timestamps.')

if __name__=='__main__':main()
