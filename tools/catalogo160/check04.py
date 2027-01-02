import json,zlib,struct,pathlib
root=pathlib.Path(__file__).parent
rows=json.loads((root/'batch04.json').read_text())
out=root/'batch04'
for name,h,w,d,*rest in rows:
 b=(out/(name+'.cassa')).read_bytes()
 assert b[:4]==b'CSZ1'
 data=zlib.decompress(b[4:]);n,a,c,e=struct.unpack_from('<4I',data);short=bool(n&0x80000000);n&=0x7fffffff;s=2 if short else 4;start=16+14*n
 assert len(data)==start+s*(a+c+e)
 ids=struct.unpack_from('<'+('H' if short else 'I')*(a+c+e),data,start)
 assert max(ids)<n and all(x%3==0 for x in (a,c,e))
 xyz=list(zip(*struct.iter_unpack('<3h',data[16:16+6*n])))
 size=[(max(v)-min(v))/20 for v in xyz]
 print(name,len(b),(out/'atlas.webp').stat().st_size,*[round(x-y,2) for x,y in zip(size,[w,h,d])])


