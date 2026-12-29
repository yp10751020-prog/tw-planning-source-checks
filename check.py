import json,hashlib,urllib.request,urllib.parse,sys,pathlib,sqlite3,datetime
P=pathlib.Path
def verify(r,data):
 return data.startswith(b'%PDF-') and len(data)==r['size'] and hashlib.sha256(data).hexdigest()==r['sha256']
def main(root):
 root.mkdir(exist_ok=True,parents=True)
 db=sqlite3.connect(root/'history.sqlite')
 db.execute('create table if not exists checks(at text, name text, status text, digest text)')
 bad=0
 for r in json.loads(P(__file__).with_name('sources.json').read_text()):
  digest=None
  try:
   if urllib.parse.urlsplit(r['url']).netloc!='w3fs.tainan.gov.tw':raise ValueError('origin')
   with urllib.request.urlopen(r['url'],timeout=45) as f:
    if urllib.parse.urlsplit(f.url).netloc!='w3fs.tainan.gov.tw':raise ValueError('redirect')
    data=f.read(r['size']+1)
   if not verify(r,data):raise ValueError('source changed or invalid')
   digest=r['sha256']
   dst=root/(digest+'.pdf')
   if not dst.exists() or not verify(r,dst.read_bytes()):
    tmp=dst.with_suffix('.tmp');tmp.write_bytes(data);tmp.replace(dst)
   status='verified'
  except Exception as exc:
   status='hold '+str(exc)[:100];bad+=1
  db.execute('insert into checks values(?,?,?,?)',(datetime.datetime.now(datetime.timezone.utc).isoformat(),r['name'],status,digest));db.commit()
  print(r['name'],status,digest,flush=True)
 db.close()
 return bad
if __name__=='__main__':sys.exit(main(P(sys.argv[1])))
