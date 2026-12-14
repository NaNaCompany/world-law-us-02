"""Validate the actual combined tree and replay all original immutable-release public guards."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
import base64,hashlib,importlib.util,json,re,sys,xml.etree.ElementTree as ET
from legacy_view_v4 import run_previous_public_assertions
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us-02/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=registry['documents'];assert len(docs)==registry['totalDocuments']==registry['distinctCodeSections']==5729 and registry['distinctRetainedBodyHashes']==5713
raw=(ROOT/release['protectedManifestPath']).read_bytes();assert sha(raw)==release['protectedManifestSha256'];protected=json.loads(raw)['files']
for name,expected in protected.items():assert (ROOT/name).is_file() and sha((ROOT/name).read_bytes())==expected['sha256'] and (ROOT/name).stat().st_size==expected['bytes'],('Old protected file changed',name)
oldparts=[('catalog-shards/us-title2-pl119-154-20261214.json', '0d2dcf3ad9aaefc59e51fd5d4d0d007a24351e31974ad2f47c348961a4caf3b6'), ('catalog-shards/us-title12-pl119-154-20261214.json', 'af31bfc626119f07be979251a44f1fd0ac36425ba95acca1d981209cb82e5e1a'), ('catalog-shards/us-title13-pl119-154-20261214.json', '2b9143140132bc2521d57fef12018736fab4f3091fed6b27885249d265463a6f'), ('catalog-shards/us-title14-pl119-154-20261214.json', 'b24b95dada36d76d67f683e1cdfc5c241f1ce053fa06697bae357e9cf1e5bb06')];olddocs=[]
for name,digest in oldparts:
 raw=(ROOT/name).read_bytes();assert sha(raw)==digest;olddocs+=json.loads(raw)['documents']
newraw=(ROOT/release['newCatalogPath']).read_bytes();assert sha(newraw)==release['newCatalogSha256']=='7bb2ce2c6b459e4e806486c31c2d9b59a7dca43a9a36e53c029d0e2f5dcf4e58';new=json.loads(newraw);assert len(olddocs)==3224 and len(new['documents'])==2505 and docs==olddocs+new['documents'] and load(ROOT/'additions-catalog.json')==load(ROOT/'document-manifest.json')==registry
previous=run_previous_public_assertions(ROOT,release)
manifest=load(ROOT/'site-manifest.json');actualhtml={f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*.html')};assert actualhtml==set(manifest['pages']) and len(actualhtml)==5733
class HTML(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.canon=[];self.text=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t=='a' and 'href' in a:self.links.append(a['href'])
  if t=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
 def handle_data(self,t):self.text.append(t)
links=0
for name in sorted(actualhtml):
 html=(ROOT/name).read_text(encoding='utf-8');assert sha(html)==manifest['pages'][name];q=HTML();q.feed(html);q.close();url=BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name);assert q.canon==[url]
 for token in ['G-2ZYSF0173P','GTM-NV2WWQXB','9f3423bb0d034d91bbe1a12afeff2429','ca-pub-9767176956440077','https://nanalab.kr/src_cdn/banner/astra.js','data-nana-publisher="gtm-noscript"','https://www.googletagmanager.com/ns.html?id=GTM-NV2WWQXB']:assert token in html,(name,token)
 assert html.index('data-nana-local-guard')<html.index('https://nanalab.kr/src_cdn/banner/astra.js')<html.index('pagead2.googlesyndication.com') and 'frame-src &apos;none&apos;' in html and 'connect-src &apos;self&apos;' in html and not re.search(r'<meta[^>]+(?:name=["\']robots["\'][^>]+noindex|http-equiv=["\']refresh)',html,re.I)
 for href in q.links:
  target=urljoin(url,href)
  if target.startswith(BASE):
   rel=urlsplit(target).path[len(urlsplit(BASE).path):];local=ROOT/(rel+'index.html' if not rel or rel.endswith('/') else rel);assert local.is_file(),(name,href)
   if local.suffix=='.html':assert local.relative_to(ROOT).as_posix() in actualhtml
   links+=1
assert len({d['id'] for d in docs})==len({d['sourceIdentifier'] for d in docs})==len({d['sourceSnapshotIdentityKey'] for d in docs})==5729 and len({d['retainedStatutoryBodySha256'] for d in docs})==5713
configs={2: {'count': 1028, 'hashes': 1028, 'source': '9597fbec3ad28092b7ed17ff237857589db1dd1e2bc2f38ace99403d44ce09eb', 'archive': '3ad6672702c18ff48d05ff781442ed4169d3e975ecae820d9a193babedaea9fc', 'created': '2026-04-17T11:05:21', 'renderer': 'uslm-section-text-v10-title2', 'chars': 1463270, 'partial': 2, 'tables': 2, 'aliases': 5, 'positive': False}, 12: {'count': 1685, 'hashes': 1674, 'source': '486b910383114c90ab0561c9f80ca9879b0dffa3d047a3ea00dfdf1698ce7f1e', 'archive': 'cdf9b00cd6f4111f7ec9d85db36bb8317aed34d5be5903ef4f03df723ecf90bf', 'created': '2026-07-23T12:27:02', 'renderer': 'uslm-section-text-v11-title12', 'chars': 5809788, 'partial': 3, 'tables': 4, 'aliases': 169, 'positive': False}, 13: {'count': 65, 'hashes': 65, 'source': '6bacc3f098e6536c37ffb6565769f7ccce7449a56b8a6f11cdf33765ec3aa75e', 'archive': '6f0a4024be41ce98bcbd8f266e8e9a3864cbb9bffe52267aee70f2f247dd0277', 'created': '2025-08-11T12:10:45', 'renderer': 'uslm-section-text-v12-title13', 'chars': 53558, 'partial': 0, 'tables': 0, 'aliases': 0, 'positive': True}, 14: {'count': 446, 'hashes': 446, 'source': 'ea788931f5a545cc09656d6ecec73aeaa25763d30ffd242d8139852851b518f8', 'archive': 'ff93f0b9cad9bbbd20d054ec6b4c8892730eb75ccb3ca00781e018524cfcea1b', 'created': '2026-03-26T12:24:59', 'renderer': 'uslm-section-text-v13-title14', 'chars': 566164, 'partial': 0, 'tables': 0, 'aliases': 0, 'positive': True}, 15: {'count': 2505, 'hashes': 2502, 'source': 'd4b124c9b5ae41ea70fae21238d97548a1bed3ece5909184abac70c57cce569c', 'archive': '5661833d7bf04474faf724eb7740afe0cd0b614b332715aa6e1da8e5f2cecc75', 'created': '2026-10-23T11:35:28', 'renderer': 'uslm-section-text-v14-title15', 'chars': 7817782, 'partial': 3, 'tables': 2, 'figures': 8, 'aliases': 224, 'positive': False}}
private={};renderers={};assert len(sys.argv) in [1,6]
for title,c in configs.items():
 spec=importlib.util.spec_from_file_location('title'+str(title),ROOT/('scripts/source_projection_us_title'+str(title)+'.py'));p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);renderers[title]=p;assert p.VERSION==c['renderer']
 if len(sys.argv)==6:
  task=Path(sys.argv[{2:1,12:2,13:3,14:4,15:5}[title]]).resolve();raw=(task/('title'+str(title).zfill(2)+'-source.xml')).read_bytes();assert sha(raw)==c['source'];source=ET.fromstring(raw);intake=load(task/'intake.json');review=load(task/'source-review.json');assert review['passed'] and review['privateSourcesProjected']==c['count'] and review['negativeCasesRejected']=={2:60,12:80,13:60,14:60,15:120}[title]
  private[title]={'task':task,'nodes':{n.attrib.get('id'):n for n in source.iter() if p.local(n.tag)=='section'},'sources':{d['sourceSnapshotIdentityKey']:d for d in intake['documents'] if d['ownCodeSectionCandidate']},'review':{d['sourceSnapshotIdentityKey']:d for d in review['documents']}}
  if title==15:assert sha((task/'source-review.json').read_bytes())==release['newSourceReviewSha256'] and load(task/'empty-source-classification.json')['passed']
counts={t:{'count':0,'chars':0,'partial':0,'tables':0,'figures':0,'aliases':0,'hashes':set()} for t in configs};leaves=omissions=negative=0
samples={2: {'/us/usc/t2/s631', '/us/usc/t2/s6314', '/us/usc/t2/s904', '/us/usc/t2/s185', '/us/usc/t2/s4508', '/us/usc/t2/s4108'}, 12: {'/us/usc/t12/s1464', '/us/usc/t12/s1715z–13b', '/us/usc/t12/s1467a', '/us/usc/t12/s1745', '/us/usc/t12/s192', '/us/usc/t12/s2277a–10c', '/us/usc/t12/s1738', '/us/usc/t12/s1441'}, 13: {'/us/usc/t13/s141', '/us/usc/t13/s9', '/us/usc/t13/s1', '/us/usc/t13/s211', '/us/usc/t13/s401', '/us/usc/t13/s23'}, 14: {'/us/usc/t14/s2516', '/us/usc/t14/s2533', '/us/usc/t14/s1133', '/us/usc/t14/s5109', '/us/usc/t14/s101', '/us/usc/t14/s2125'}, 15: {'/us/usc/t15/s77f', '/us/usc/t15/s46', '/us/usc/t15/s636', '/us/usc/t15/s206', '/us/usc/t15/s290e', '/us/usc/t15/s77ttt', '/us/usc/t15/s204', '/us/usc/t15/s1720', '/us/usc/t15/s8302', '/us/usc/t15/s45', '/us/usc/t15/s1278', '/us/usc/t15/s4502'}}
for d in docs:
 title=d['codeTitle'];c=configs[title];k=counts[title];k['count']+=1;k['hashes'].add(d['retainedStatutoryBodySha256']);p=renderers[title]
 assert d['repository']=='world-law-us-02' and d['country']=='US' and d['kind']=='statutory-code-section' and d['documentLanguage']=='en' and d['machineTranslation'] is False and d['sourceIdentifier']=='/us/usc/t'+str(title)+'/s'+d['sectionNumber']
 assert re.fullmatch(r'us-usc-t'+str(title)+r'-s[0-9][a-z0-9]*(?:-[a-z0-9]+)*-pl119-154-'+c['source'][:12],d['id']) and d['sourceSnapshotIdentityKey']==d['sourceIdentifier']+'|'+d['sourceSectionXMLSha256']
 route=d['id'][len('us-usc-t'+str(title)+'-'):].split('-pl119')[0];assert d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t'+str(title)+'/'+route+'/' and d['sourceSha256']==c['source'] and d['archiveSha256']==c['archive'] and d['sourceData']=='https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc'+str(title).zfill(2)+'@119-154.zip'
 assert d['sourceXMLCreatedMetadata']==c['created'] and d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['releasePointDate']=='2026-12-02' and d['positiveLawTitleMetadataObserved'] is c['positive'] and d['currentLegalForceCertified'] is False and d['authoritativePromulgatedOriginal'] is False and d['effectiveDate'] is None and d['originalExecutionDate'] is None
 assert d['sourceCredit'] and d['sourceContext'][0]['sourceIdentifier']=='/us/usc/t'+str(title) and d['sourceReuseReview']['retainedBodyOnlyApproved'] and d['sourceReuseReview']['sourceSha256']==c['source'] and d['sourceReuseReview']['sourceIdentifier']==d['sourceIdentifier'] and d['structuredRendering']['renderer']==c['renderer']
 assert d['localPath']=='world-laws/'+d['id']+'.html' and d['canonicalUrl']==BASE+d['localPath'];body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256'];html=(ROOT/d['localPath']).read_text(encoding='utf-8');assert html.count(body)==1 and not re.search(r'<(?:table|img|svg|math)(?:\s|>)',body,re.I);q=HTML();q.feed(html);visible=''.join(q.text);assert d['sourceCredit'] in visible and d['versionLabel'] in visible and all(str(r['heading'] or r['sourceIdentifier']) in visible for r in d['sourceContext'])
 tables=sum(o['reason']=='table' for o in d['omissions']);figures=sum(o['reason']=='figure' for o in d['omissions']);media=[o for o in d['omissions'] if o['reason'] in ['table','figure','formula']];assert bool(media)==d['officialSourceExcerpt'];k['partial']+=bool(media);k['tables']+=tables;k['figures']+=figures;k['aliases']+=bool(d['officialIndexAddressAlias']);k['chars']+=d['retainedStatutoryBodyNonWhitespaceCharacters']
 if media:assert 'Partial reproduction.' in visible and 'PARTIAL REPRODUCTION' in visible
 if title==15:assert d['sourceExcerptMediaReasons']==sorted({o['reason'] for o in media}) and (not media or d['sourceExcerptReason'] in visible)
 if d.get('retainedEmptyRepealedSubdivisionLabels'):assert 'empty repealed subdivision' in visible and all(n['originalRetainedLabelText'].strip() in visible for n in d['retainedEmptyRepealedSubdivisionLabels'])
 if d.get('sameWordingDifferentContext'):
  for peer in d['sameWordingDifferentContext']['peerIDs']:assert 'href="'+BASE+'world-laws/'+peer+'.html"' in html
 if private:
  v=private[title];key=d['sourceSnapshotIdentityKey'];r=v['review'][key];node=v['nodes'][v['sources'][key]['attributes']['id']];assert sha(ET.tostring(node,encoding='utf-8'))==d['sourceSectionXMLSha256'];tree=p.xml_tree(node);rendered,text,structured,omit=p.render(tree,d['sourcePage']);proof=p.verify_projection(tree,body);original=p.normative_body(node)
  assert rendered==body==load(v['task']/r['projectedBodyPath'])['html'] and structured==d['structuredRendering'] and omit==d['omissions'] and proof==d['projection'] and sha(original)==d['retainedStatutoryBodySha256'] and len(original)==d['retainedStatutoryBodyCharacters'] and len(''.join(original.split()))==d['retainedStatutoryBodyNonWhitespaceCharacters'] and d['sourceCredit']==r['sourceCredit'] and d['sourceContext']==r['sourceContext'] and r['sourceCreditContainerMatched'] and r['retainedOwnCodeAndFactualNoticesReuseApproved']
  leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
  if d['sourceIdentifier'] in samples[title]:
   bad,n=re.subn(r'(<span data-ul="\d+">)',r'\1CORRUPTED',body,count=1);assert n==1
   try:p.verify_projection(tree,bad)
   except AssertionError:negative+=1
   else:raise AssertionError('Corrupted actual body accepted')
for t,c in configs.items():
 k=counts[t];assert k['count']==c['count'] and len(k['hashes'])==c['hashes'] and k['chars']==c['chars'] and k['partial']==c['partial'] and k['tables']==c['tables'] and k['figures']==c.get('figures',0) and k['aliases']==c['aliases']
if private:assert leaves==410972 and omissions==11876 and negative==38
urls=[n.text for n in ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')];expected={BASE+('' if n=='index.html' else n[:-10] if n.endswith('/index.html') else n) for n in actualhtml};assert len(urls)==len(set(urls))==5733 and set(urls)==expected and 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text() and BASE+'sitemap.xml' in (ROOT/'robots.txt').read_text()
result={'passed':True,'sourceSnapshotRecords':5729,'distinctCodeIdentifiers':5729,'distinctRetainedBodyHashes':5713,'newSourceSnapshotRecords':2505,'htmlPages':5733,'sitemapURLs':5733,'internalLinksChecked':links,'privateOfficialSourcesReprojected':5729 if private else 0,'retainedLeaves':leaves,'positionOmissions':omissions,'partialTableOmissionDocuments':7,'partialFigureOmissionDocuments':1,'partialAnyMediaOmissionDocuments':8,'newPartialTableOmissionDocuments':2,'newPartialFigureOmissionDocuments':1,'newPartialAnyMediaOmissionDocuments':3,'newSourceCorruptionChecks':120 if private else 0,'actualPublicBodyCorruptionChecks':negative,'allPreviousStrictPublicAssertionsPassed':previous['passed'],'previousReleaseHTMLChecked':3228,'allPrevious3224BodyHTMLJSONCatalogRenderersTemplatesUnchanged':True,'allFourPublisherTagsAndNoscript':True,'localPreviewGuardBeforeNetworkScripts':True,'centralBookBannerInEveryHTML':True,'originalUS8405RepositoryModified':False,'humanLegalReview':False,'nationalCompletenessCertified':False,'currentLegalForceCertified':False}
if private:
 out=private[15]['task']/'source-check.json';raw=(json.dumps(result,indent=2)+'\n').encode()
 if out.exists():assert out.read_bytes()==raw
 else:out.write_bytes(raw)
print(json.dumps(result),flush=True)
