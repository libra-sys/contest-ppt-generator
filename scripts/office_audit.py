from audit_type import *
src,dst,control,renders,empty,result,faces=sys.argv[1:]
with ZipFile(dst) as z,ZipFile(control,'x') as out:
 for item in z.infolist():
  data=z.read(item)
  if re.fullmatch(r'ppt/slides/slide\d+.xml',item.filename):
   root=E.fromstring(data);tree=root.find('.//{*}spTree')
   for h in list(tree)[2:]:
    if h.tag.endswith('}sp') and h.find('.//'+A+'t') is not None:tree.remove(h)
   data=E.tostring(root)
  out.writestr(item,data)
import subprocess
for f,d in [(dst,renders),(control,empty)]:
 subprocess.run(['pwsh','-NoProfile','-File',str(Path(__file__).with_name('office_render.ps1')),f,d],check=True)
images=[(Path(renders)/p.name,p) for p in sorted(Path(empty).glob('*.png'),key=lambda p:int(p.stem))]
report=check(src,dst,images,Path(renders)/'fonts.pdf',faces.split(','))
Path(result).write_text(json.dumps(report,ensure_ascii=False,indent=2,default=int),encoding='utf8')
if any(p['review'] for p in report):sys.exit('Review edge or overlap flags')
