from typography import *
from PIL import Image
import numpy as np, pymupdf,sys
def inspect_page(root,old,actual,blank,canvas):
 def texts(r):return {h.find('.//{*}cNvPr').get('name'):h for h in r.findall('.//{*}sp') if h.find('.//'+A+'t') is not None}
 now,prior=texts(root),texts(old)
 assert now and now.keys()==prior.keys()
 pic=np.asarray(Image.open(actual).convert('RGB'),dtype=int)
 mask=np.abs(pic-np.asarray(Image.open(blank).convert('RGB'))).max(2)>24
 scale=np.array([pic.shape[1],pic.shape[0]])/canvas
 rows=[];errors=[]
 for n,h in now.items():
  assert ''.join(h.itertext())==''.join(prior[n].itertext())
  props=h.findall('.//'+A+'rPr')+h.findall('.//'+A+'defRPr')
  fonts=[]
  for r in props:
   pair=[r.find(A+tag).get('typeface') for tag in ('ea','latin')]
   assert all(f and not f.startswith('+') for f in pair) and r.get('lang')
   if pair not in fonts:fonts.append(pair)
  tr=h.find('.//'+A+'xfrm')
  x,y,w,b=[int(v) for a in tr for v in a.attrib.values()]
  x,y=np.rint([x,y]*scale).astype(int);w,b=np.rint([w,b]*scale).astype(int)
  if min(x,y)<0 or x+w>pic.shape[1] or y+b>pic.shape[0]:errors.append((n,'frame'))
  yy,xx=np.where(mask[y:y+b,x:x+w])
  if not len(xx):errors.append((n,'invisible'));continue
  ink=[x+xx.min(),y+yy.min(),x+xx.max()+1,y+yy.max()+1]
  if 0 in (xx.min(),yy.min(),w-1-xx.max(),b-1-yy.max()):errors.append((n,'edge'))
  for row in rows:
   l,t,r,d=row['ink']
   if min(r,ink[2])>max(l,ink[0]) and min(d,ink[3])>max(t,ink[1]):errors.append((n,row['name'],'intersection'))
  rows.append(dict(name=n,text=''.join(h.itertext()),fonts=fonts,pt=int(props[0].get('sz'))/100,spacing=int(props[0].get('spc','0'))/100,frame=[x,y,w,b],ink=ink))
 return dict(rows=rows,review=errors)
def check(src,dst,images,pdf,allowed):
 result=[]
 with ZipFile(src) as a,ZipFile(dst) as b,pymupdf.open(pdf) as doc:
  assert b.testzip() is None and len(doc)==len(images)
  assert set(a.namelist())==set(b.namelist())
  for path in a.namelist():
   if not re.fullmatch(r'ppt/slides/slide\d+.xml',path):assert a.read(path)==b.read(path)
  size=E.fromstring(b.read('ppt/presentation.xml')).find('{*}sldSz')
  for i,(act,blank) in enumerate(images):
   path='ppt/slides/slide%d.xml'%(i+1)
   item=inspect_page(E.fromstring(b.read(path)),E.fromstring(a.read(path)),act,blank,np.array([int(size.get(t)) for t in ('cx','cy')]))
   item['pdfFonts']=sorted({x[3].split('+')[-1] for x in doc[i].get_fonts()})
   assert set(item['pdfFonts'])<=set(allowed),item['pdfFonts']
   result.append(item)
 return result
