from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import re,json
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
def add(p,k,**kw):return E.SubElement(p,A+k,**kw)
def color(p,c,alpha=100000):
 x=add(p,'srgbClr',val=c)
 if alpha!=100000:add(x,'alpha',val=str(alpha))
def glow(p,c,r,a):
 e=p.find(A+'effectLst')
 if e is None:e=add(p,'effectLst')
 color(add(e,'outerShdw',blurRad=str(round(r*12700)),dist='0',dir='0',algn='ctr',rotWithShape='0'),c,a)
def gradient(p,colors):
 old=next(x for x in p if E.QName(x).localname in ['solidFill','gradFill'])
 g=E.Element(A+'gradFill');p.replace(old,g);l=add(g,'gsLst')
 for j,c in enumerate(colors):color(add(l,'gs',pos=str(round(100000*j/(len(colors)-1)))),c)
 add(g,'lin',ang='5400000',scaled='0')

def validate_shape(h):
 """Reject unsupported shapes rather than flatten their typography silently."""
 if E.QName(h).localname!='sp':
  raise ValueError('Only flat text shapes are supported; groups/tables require source-level editing')
 tr=h.find('./{*}spPr/'+A+'xfrm')
 if tr is None or tr.find(A+'off') is None or tr.find(A+'ext') is None:
  raise ValueError('Inherited geometry is unsupported')
 if any(int(tr.get(k,'0')) for k in ['rot','flipH','flipV']):
  raise ValueError('Rotated/flipped text requires source-level editing')
 body=h.find('./{*}txBody/'+A+'bodyPr')
 if body is None or body.get('vert','horz')!='horz' or int(body.get('rot','0')):
  raise ValueError('Only horizontal text is supported')
 signatures=[]
 for run in h.findall('.//'+A+'r')+h.findall('.//'+A+'fld'):
  if run.find(A+'t') is None:continue
  props=run.find(A+'rPr')
  if props is None:raise ValueError('Inherited run styles require source-level editing')
  signatures.append(E.tostring(props,method='c14n'))
 if len(set(signatures))>1:
  raise ValueError('Mixed run styles: edit per run in the source generator')
def apply(h,style,style_pad=0):
 validate_shape(h)
 ea,latin,size,b,i,spacing,dx,dy,paint=style
 off=h.find('.//'+A+'off')
 for key,d in zip('xy',[dx,dy]):off.set(key,str(int(off.get(key))+round(d*9525)))
 if style_pad and h.find('.//'+A+'pPr').get('algn')=='l':
  body=h.find('.//'+A+'bodyPr');ext=h.find('.//'+A+'xfrm/'+A+'ext')
  pad=round(style_pad*9525);off.set('x',str(int(off.get('x'))-pad));ext.set('cx',str(int(ext.get('cx'))+pad));body.set('lIns',str(int(body.get('lIns','0'))+pad))
 for r in list(h.iter()):
  if E.QName(r).localname not in ['rPr','defRPr','endParaRPr']:continue
  r.attrib.update(dict(lang='zh-CN',altLang='en-US',sz=str(round(size*100)),b=str(b),i=str(i),spc=str(round(spacing*100))))
  for k,f in [('latin',latin),('ea',ea),('cs',latin)]:
   t=r.find(A+k)
   if t is None:t=add(r,k)
   t.set('typeface',f)
  if paint and r.find(A+'solidFill') is not None:
   if isinstance(paint,list):gradient(r,paint)
   else:r.find(A+'solidFill')[0].set('val',paint)
def build(src,dst,styles,decor):
 if src.resolve()==dst.resolve():raise ValueError(src)
 pending=[]
 with ZipFile(src) as z:
  for item in z.infolist():
   data=z.read(item)
   if re.fullmatch(r'ppt/slides/slide\d+.xml',item.filename):
    root=E.fromstring(data);tree=root.find('.//{*}spTree')
    for h in list(tree)[2:]:
     name=h.find('.//{*}cNvPr').get('name')
     if h.find('.//'+A+'t') is not None:apply(h,*styles(item.filename,name,''.join(h.itertext())))
     else:decor(h,name)
    data=E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
   pending.append((item,data))
 # Validate the whole plan before creating an output file.
 with ZipFile(dst,'x') as out:
  for item,data in pending:out.writestr(item,data)
