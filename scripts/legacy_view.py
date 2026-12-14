"""Present the immutable previous release to its unchanged validation assertions.

The combined validator separately enumerates the actual current tree. This view
contains only the previously published files, with exact original metadata bytes.
"""
from pathlib import Path,PurePosixPath
import base64,json,hashlib

class LegacyPath:
 def __init__(self,root,relative,manifest,snapshot):self.root=root;self.relative=PurePosixPath(relative);self.manifest=manifest;self.snapshot=snapshot
 def __truediv__(self,part):return LegacyPath(self.root,self.relative/part,self.manifest,self.snapshot)
 def __fspath__(self):return str(self.root/self.relative.as_posix())
 def __str__(self):return self.__fspath__()
 @property
 def suffix(self):return self.relative.suffix
 @property
 def name(self):return self.relative.name
 def relative_to(self,other):assert isinstance(other,LegacyPath) and other.relative==PurePosixPath('.');return self.relative
 def is_file(self):return self.relative.as_posix() in self.manifest['files']
 def read_bytes(self):
  name=self.relative.as_posix();assert name in self.manifest['files'],('Not in previous release',name)
  if name in self.snapshot['filesBase64']:raw=base64.b64decode(self.snapshot['filesBase64'][name],validate=True)
  else:
   target=self.snapshot['aliases'].get(name,name);raw=(self.root/target).read_bytes()
  expected=self.manifest['files'][name];assert hashlib.sha256(raw).hexdigest()==expected['sha256'] and len(raw)==expected['bytes'],('Previous release bytes changed',name)
  return raw
 def read_text(self,encoding='utf-8'):return self.read_bytes().decode(encoding)
 def rglob(self,pattern):
  assert self.relative==PurePosixPath('.') and pattern=='*.html'
  return iter(LegacyPath(self.root,n,self.manifest,self.snapshot) for n in self.manifest['files'] if n.endswith('.html'))

def run_previous_public_assertions(root,release):
 import sys,contextlib,io
 raw=(root/release['previousFullManifestPath']).read_bytes();assert hashlib.sha256(raw).hexdigest()==release['previousFullManifestSha256'];manifest=json.loads(raw)
 raw=(root/release['previousMutableSnapshotPath']).read_bytes();assert hashlib.sha256(raw).hexdigest()==release['previousMutableSnapshotSha256'];snapshot=json.loads(raw)
 code=(root/'scripts/validate_title2_v1.py').read_bytes();assert hashlib.sha256(code).hexdigest()==release['previousValidatorSha256'];source=code.decode('utf-8');old="ROOT=Path(__file__).resolve().parents[1];BASE=";assert source.count(old)==1
 # Change only the filesystem view; preserve every original assertion verbatim.
 source=source.replace(old,'ROOT=PREVIOUS_IMMUTABLE_VIEW;BASE=',1);argv=sys.argv[:];stream=io.StringIO()
 try:
  sys.argv=[str(root/'scripts/validate_title2_v1.py')]
  with contextlib.redirect_stdout(stream):exec(compile(source,str(root/'scripts/validate_title2_v1.py'),'exec'),{'__file__':str(root/'scripts/validate_title2_v1.py'),'__name__':'__main__','PREVIOUS_IMMUTABLE_VIEW':LegacyPath(root,'.',manifest,snapshot)})
 finally:sys.argv=argv
 result=json.loads(stream.getvalue());assert result['passed'] and result['sourceSnapshotRecords']==1028 and result['htmlPages']==1032 and result['internalLinksChecked']==13386
 return result
