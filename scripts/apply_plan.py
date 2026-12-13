"""Apply explicit per-slide, per-shape styles to flat single-style text boxes."""
from typography import *
import sys
def patch(source,target,plan,inventory):
 names={n for f in inventory for n in f['names']}
 def select(part,name,text):
  entry=plan[part][name]
  if entry['text']!=text:raise ValueError(name+' text changed')
  s=entry['style']
  if set(s[:2])-names:raise ValueError(name+' missing font')
  return s,entry.get('pad_px',0)
 build(Path(source),Path(target),select,lambda h,n:None)
if __name__=='__main__':
 patch(*sys.argv[1:3],*[json.loads(Path(p).read_text(encoding='utf-8-sig')) for p in sys.argv[3:5]])
