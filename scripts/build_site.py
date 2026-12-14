"""Build pinned original US Title2 snapshots; interface language does not translate bodies."""
from pathlib import Path
from datetime import datetime,timezone
from html import escape
import hashlib,json,os
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us-02/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 tmp=p.with_name(p.name+'.build-tmp');assert not tmp.exists();tmp.write_bytes(raw);assert tmp.read_bytes()==raw;os.replace(tmp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=registry['documents'];assert len(docs)==registry['totalDocuments']==1028
raw=(ROOT/release['catalogPath']).read_bytes();assert sha(raw)==release['catalogSha256'] and len(raw)==release['catalogBytes'] and json.loads(raw)==registry
for name,digest in release['sourceTemplates'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title2.py').read_bytes())==release['rendererSha256'] and sha((ROOT/'scripts/source_projection_us_title2-pins.json').read_bytes())==release['pinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8');pages={}
def page(title,url,language,body):return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',language)+body+suffix
for j,d in enumerate(docs):
 assert d['codeTitle']==2 and d['repository']=='world-law-us-02' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+'">U.S. Code directory · Title 2</a>'
 if j:nav+='<a rel="prev" href="'+docs[j-1]['canonicalUrl']+'">Previous section</a>'
 if j+1<len(docs):nav+='<a rel="next" href="'+docs[j+1]['canonicalUrl']+'">Next section</a>'
 nav+='</nav>'
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Original legislative citation':d['sourceCredit'],'XML created (metadata,not commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Official XML SHA-256':d['sourceSha256'],'Retained code body SHA-256':d['retainedStatutoryBodySha256']}
 metadata='<details class="source-facts"><summary>Source and edition</summary><dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+('<a href="'+escape(v)+'">'+escape(v)+'</a>' if k=='Official source' else escape(v))+'</dd>' for k,v in facts.items())+'</dl></details>'
 context='<p class="scope">Official non-positive-law Title 2 code compilation. The entire title is not certified enacted as one Act. Source release, XML creation, retrieval, individual commencement and current legal force are distinct; current force is not independently certified.</p><details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 if d['officialSourceExcerpt']:context+='<p class="scope"><strong>Partial reproduction.</strong> Normative source tables are omitted. <a href="'+escape(d['sourcePage'])+'">Consult the official source for them.</a></p>'
 if d['retainedInlineFactualRepealNotices']:context+='<p class="scope">Marked code repeal labels are factual source annotations. Operative clauses following a label remain preserved; the whole mixed container is not classified as a repeal notice.</p>'
 same=d.get('crossExistingSameWordingDifferentContext')
 if same:context+='<p class="scope">The same appropriation-authorization sentence appears in separate legal contexts: '+', '.join('<a href="'+escape(r['canonicalUrl'])+'">'+escape(r['sourceIdentifier'])+'</a>' for r in same['previousSources'])+'. Separate citations and statutory contexts are preserved; this is not additional unique wording.</p>'
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context+body+'</article>'
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes, figures, tables, formulas and external material omitted at marked source positions; factual citations retained separately. No missing wording reconstructed. No government endorsement. <a href="'+BASE+'LICENSE.md">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)
languages={'ko':('','미국 법령 · Title 2'),'en':('en/','United States legislation · Title 2'),'zh':('zh/','美国法律 · 第2编'),'es':('es/','Legislación de Estados Unidos · Título 2')}
scopes={'ko':'미국 연방법전 Title 2 영어 원문 1,028건. 편 전체가 단일 법률로 제정된 실정법 편찬본은 아닙니다. 표를 생략한 부분 재현 2건. 본문 없는 폐지·이관 등 584블록과 주석 안의 조문 26개는 본문 페이지 수에서 제외합니다. 주석·그림·표·수식은 표시된 위치에서 생략합니다. 전수 수록이나 현재 효력을 보증하지 않습니다.','en':'1,028 original English Title 2 code snapshots; a non-positive-law compilation, not one Act. Two partial reproductions omit tables. 584 empty status blocks and 26 note-contained sections are excluded from body counts. Notes, figures, tables and formulas are omitted at marked positions. No completeness or current-force certification.','zh':'美国法典第2编英语原文1,028份，为非实定法编纂，非整编作为单一法律制定。2份因省略表格而为部分再现。584个空状态区块及注释内26条不计为正文页。注释、图、表和公式在标示位置省略。不保证完整收录或当前效力。','es':'1.028 textos originales en inglés del Título 2, compilación no promulgada íntegramente como una sola ley. Dos reproducciones parciales omiten tablas. 584 bloques vacíos de estado y 26 secciones dentro de notas no cuentan como páginas de texto. Notas, figuras, tablas y fórmulas omitidas en posiciones marcadas. Sin garantía de cobertura completa ni vigencia actual.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
for lang,(path,label) in languages.items():pages[path+'index.html']=page(label,BASE+path,lang,'<h1>'+escape(label)+'</h1><p class="scope">'+scopes[lang]+'</p><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a></p><ol>'+items+'</ol><footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Interface language does not translate the original English statutory body.</footer>')
assert len(pages)==1032
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
urls=[BASE+path for path,_ in languages.values()]+[d['canonicalUrl'] for d in docs];assert len(set(urls))==1032
put(ROOT/'sitemap.xml',('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(url)+'</loc></url>\n' for url in urls)+'</urlset>\n').encode())
put(ROOT/'robots.txt',('User-agent: *\nAllow: /\n\nSitemap: '+BASE+'sitemap.xml\n').encode())
counts={'distinctCodeSections':1028,'sourceSnapshotRecords':1028,'sourceTitlePackages':1,'localNormativeBodyDocuments':1026,'sourceExcerptDocuments':2,'localLawDocuments':1028,'localHtmlPages':1032,'sitemapUrls':1032,'noteContainedSectionsNotCounted':26,'emptyStatusOnlySourceBlocksNotCounted':584}
publication={'schemaVersion':1,'repository':'world-law-us-02','publicBase':BASE,'counts':counts,'asOf':release['asOf'],'languages':list(languages),'languagePaths':{k:v[0] for k,v in languages.items()},'sourceFamily':registry['sourceFamily'],'sourceFamilies':[registry['sourceFamily']],'officialRelease':'Online@119-154','textOnly':True,'pdfsProvided':False,'imagesProvided':False,'machineTranslation':False,'allFourPublisherIntegrationsInEveryHTML':True,'GTMNoscriptInEveryHTML':True,'localPreviewGuardBeforeIntegrations':True,'sharedBookBanner':'https://nanalab.kr/src_cdn/banner/astra.js','nationalCompletenessCertified':False,'currentLegalForceCertified':False}
for name in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/name,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-02','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
print(json.dumps({'builtHTML':1032,'originalEnglishSourceSnapshots':1028,'sitemapURLs':1032,'machineTranslatedBodies':0}),flush=True)
