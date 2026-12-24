import hashlib,json,pathlib,urllib.request,tempfile,os,tarfile
base=pathlib.Path('.').resolve(); repo='arcadia-1/analog-arena-sky130-tools'; prefix=f'https://ghcr.io/v2/{repo}'
t=json.load(urllib.request.urlopen(f'https://ghcr.io/token?service=ghcr.io&scope=repository:{repo}:pull',timeout=30))['token']
headers={'Authorization':'Bearer '+t,'Accept':'application/vnd.oci.image.manifest.v1+json'}
manifest_digest='sha256:1a0a484b70f002c8ac0136d373d8063cdc28ee01f1b2fb0178cee79e44e74d1d'
def get(uri): return urllib.request.urlopen(urllib.request.Request(uri,headers=headers),timeout=120)
raw=get(prefix+'/manifests/'+manifest_digest).read(); assert hashlib.sha256(raw).hexdigest()==manifest_digest[7:]; m=json.loads(raw); (base/'image_manifest.json').write_bytes(raw)
for i, layer in enumerate(m['layers']):
 d=layer['digest']; p=base/'blobs'/d[7:]; print('layer',i+1,len(m['layers']),layer['size'],flush=True)
 if not p.exists():
  with get(prefix+'/blobs/'+d) as src,p.open('wb') as dst:
   while chunk:=src.read(1024*1024): dst.write(chunk)
 assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==d[7:]
 with tarfile.open(p) as tf:
  # Inspect archive boundaries and OCI whiteouts before extraction. No devices or absolute member paths.
  for member in tf.getmembers():
   path=pathlib.PurePosixPath(member.name)
   if path.is_absolute() or '..' in path.parts: raise ValueError(f'unsafe archive path {member.name}')
   if member.isdev(): print('device excluded',member.name,flush=True)
   if path.name.startswith('.wh.'): print('whiteout',member.name,flush=True)
print('downloaded and digest-checked all layers')
