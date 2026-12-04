"""Small DXF reader (no extra packages): entities with their group codes, blocks expanded into world coordinates."""
import sys
def load(p):
    L=open(p,encoding='utf-8',errors='replace').read().splitlines()
    pairs=[(L[i].strip(),L[i+1]) for i in range(0,len(L)-1,2)]
    s=[i for i,(c,v) in enumerate(pairs) if c=='2' and v=='ENTITIES'][0]
    e=[i for i,(c,v) in enumerate(pairs[s:]) if c=='0' and v=='ENDSEC'][0]+s
    ents=[];cur=None
    for c,v in pairs[s+1:e]:
        if c=='0': cur=[v,[]]; ents.append(cur)
        elif cur: cur[1].append((c,v))
    return ents, pairs
def g(d,c,i=0,f=float):
    vs=[v for k,v in d if k==c]; return f(vs[i]) if len(vs)>i else None
def pts(d):
    xs=[float(v) for k,v in d if k=='10']; ys=[float(v) for k,v in d if k=='20']; return list(zip(xs,ys))

import math
def blocks(pairs):
    out={}; cur=None; inb=False; ents=None
    s=[i for i,(c,v) in enumerate(pairs) if c=='2' and v=='BLOCKS'][0]
    e=[i for i,(c,v) in enumerate(pairs[s:]) if c=='0' and v=='ENDSEC'][0]+s
    name=None; base=(0,0); items=None; ent=None
    for c,v in pairs[s+1:e]:
        if c=='0':
            if v=='BLOCK': name=None; items=[]; ent=['BLOCK',[]]; continue
            if v=='ENDBLK':
                bd=ent[1] if ent and ent[0]=='BLOCK' else hdr
                out[name]=(base,items); name=None; ent=None; continue
            if ent and ent[0]=='BLOCK':
                hdr=ent[1]; name=g(hdr,'2',f=str); base=(g(hdr,'10') or 0, g(hdr,'20') or 0)
            ent=[v,[]]; items.append(ent)
        elif ent is not None: ent[1].append((c,v))
    return out
def flatten(ents, blk, T=lambda x,y:(x,y), layer=None, depth=0, out=None):
    """Yield (layer, kind, data) with world coords: kind line/arc/circle/text."""
    if out is None: out=[]
    for t,d in ents:
        L=g(d,'8',f=str); L = layer if (L=='0' and layer) else L
        if t=='LINE': out.append((L,'line',[T(g(d,'10'),g(d,'20')),T(g(d,'11'),g(d,'21'))]))
        elif t=='LWPOLYLINE':
            p=[T(*q) for q in pts(d)]; cl=(g(d,'70',f=int) or 0)&1
            out.append((L,'line',p+([p[0]] if cl else [])))
        elif t in('CIRCLE','ARC'):
            cx,cy,r=g(d,'10'),g(d,'20'),g(d,'40'); a0,a1=(g(d,'50') or 0, g(d,'51') or 360) if t=='ARC' else (0,360)
            if a1<a0: a1+=360
            n=24; p=[T(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
            out.append((L,'line',p))
        elif t in('MTEXT','TEXT'):
            out.append((L,'text',(T(g(d,'10'),g(d,'20')), ''.join(v for k,v in d if k in('1','3')))))
        elif t=='INSERT' and depth<6:
            nm=g(d,'2',f=str)
            if nm not in blk: continue
            (bx,by),items=blk[nm]; ix,iy=g(d,'10'),g(d,'20'); sx=g(d,'41') or 1; sy=g(d,'42') or sx; r=math.radians(g(d,'50') or 0)
            def T2(x,y,ix=ix,iy=iy,sx=sx,sy=sy,r=r,bx=bx,by=by,T=T):
                x=(x-bx)*sx; y=(y-by)*sy
                return T(ix+x*math.cos(r)-y*math.sin(r), iy+x*math.sin(r)+y*math.cos(r))
            flatten(items, blk, T2, L, depth+1, out)
        elif t=='DIMENSION': pass
    return out
