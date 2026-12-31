"""Draw the recipe illustrations into assets/art/<recipe slug>.svg.

    py tools/draw_art.py

Output is deterministic: each drawing seeds its own RNG, so re-running changes
nothing unless the code did. The canvas is 2:1 (x -120..600, y 0..360). Keep the
subject inside x 0..480 -- phones crop to about 3:2 -- and let backgrounds and
anything leaving the frame run the full width.

build.py picks a drawing up by file name, so renaming a recipe means renaming
its save() call here too.
"""
import math, random, pathlib
OUT=pathlib.Path(__file__).resolve().parent.parent/'assets'/'art'
INK='#1B1712';CREAM='#F7EFDC';RED='#C7301C';AMB='#E3A63F';OL='#6F8240';LEAF='#4F6B32'
def f(v): return f'{v:.1f}'.rstrip('0').rstrip('.')
def curve(p,closed=False):
    n=len(p); g=(lambda i:p[i%n]) if closed else (lambda i:p[max(0,min(n-1,i))])
    s=f'M{f(p[0][0])} {f(p[0][1])}'
    for i in range(n if closed else n-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        s+='C'+' '.join(f(v) for v in(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,c[0],c[1]))
    return s+('Z' if closed else '')
def blob(R,cx,cy,rx,ry,w=.015,rot=0,n=16):
    p=[];r=math.radians(rot)
    for i in range(n):
        t=2*math.pi*i/n;k=1+R.uniform(-w,w);x,y=rx*k*math.cos(t),ry*k*math.sin(t)
        p.append((cx+x*math.cos(r)-y*math.sin(r),cy+x*math.sin(r)+y*math.cos(r)))
    return curve(p,True)
def fill(d,c,o=''): return f'<path d="{d}" fill="{c}" {o}/>'
def line(d,w=3.5,c=INK,o=''): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" {o}/>'
def inked(d,c,w=3.5,dx=2.5,dy=2.5): return fill(d,c,f'transform="translate({dx} {dy})"')+line(d,w)
def group(s,t): return f'<g transform="{t}">{s}</g>'
def save(name,label,bg,body,defs=''):
    s=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-120 0 720 360" role="img" aria-label="{label}"><defs>{defs}</defs>'
       f'<rect x="-120" width="720" height="360" fill="{bg}"/><g stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>')
    (OUT/f'{name}.svg').write_text(s+'\n',encoding='utf-8',newline='\n'); print(name,len(s))
def leaf(R,x,y,s,rot,c=LEAF):   # cilantro: three lobes and a stem
    b=line('M0 14Q1 6 0 0',2.2,INK)
    d='M0 2C-5 4-13 2-12-4C-15-9-9-13-6-10C-6-17 5-18 6-10C11-13 15-8 12-4C13 2 5 4 0 2Z'
    b+=fill(d,c)+line(d,2)+line('M0 1L0-9M0 0L-7-5M0 0L7-5',1.4)
    return group(b,f'translate({f(x)} {f(y)}) rotate({f(rot)}) scale({s})')
def limewheel(x,y,r,rot=0):
    b=f'<circle r="{r}" fill="{OL}"/><circle r="{r*.86:.1f}" fill="{CREAM}"/>'
    for i in range(8):
        a=math.radians(45*i+4);c=math.radians(45*i+41);q=r*.76
        b+=f'<path d="M{f(4*math.cos((a+c)/2))} {f(4*math.sin((a+c)/2))}L{f(q*math.cos(a))} {f(q*math.sin(a))}A{f(q)} {f(q)} 0 0 1 {f(q*math.cos(c))} {f(q*math.sin(c))}Z" fill="#B5C25E"/>'
    return group(b+f'<circle r="{r}" fill="none" stroke="{INK}" stroke-width="3.2"/>',f'translate({x} {y}) rotate({rot})')

def ramen():
    R=random.Random(4);cx,cy=226,182
    b=fill(blob(R,cx+9,cy+11,156,154),'#000','opacity=".22"')
    b+=inked(blob(R,cx,cy,154,152,.006),RED)
    b+=inked(blob(R,cx,cy,136,134,.006),CREAM,2.5,1,1)
    # rim ticks
    for i in range(36):
        a=2*math.pi*i/36
        b+=line(f'M{f(cx+141*math.cos(a))} {f(cy+139*math.sin(a))}L{f(cx+147*math.cos(a+.045))} {f(cy+145*math.sin(a+.045))}',2.6,CREAM)
    broth=blob(R,cx,cy,122,120,.006); b+=fill(broth,'#A4541F')
    n=''
    # noodle bundles: parallel strands that sweep and fold
    def bundle(pts,k,gap,amp):
        s=''
        for j in range(k):
            o=(j-(k-1)/2)*gap;q=[]
            for i,(x,y) in enumerate(pts):
                x0,y0=pts[max(0,i-1)];x1,y1=pts[min(len(pts)-1,i+1)]
                L=math.hypot(x1-x0,y1-y0) or 1
                w=o+R.uniform(-amp,amp);q.append((x-(y1-y0)/L*w,y+(x1-x0)/L*w))
            d=curve(q);s+=line(d,9.5,'#6B3413')+line(d,6.4,'#F2D08A')
        return s
    n+=bundle([(95,150),(150,190),(215,205),(290,190),(360,215)],8,9,1.6)
    n+=bundle([(120,270),(165,225),(225,218),(275,250),(310,305)],8,9,1.6)
    n+=bundle([(105,215),(150,180),(205,165),(262,172),(300,215),(288,262),(240,290),(170,296),(90,280)],6,9,1.4)
    b+=f'<g clip-path="url(#br)">{n}</g>'
    for _ in range(26):
        a=R.uniform(0,6.28);r=R.uniform(88,115);q=R.uniform(2,5.5)
        x,y=cx+r*math.cos(a),cy+r*math.sin(a)
        b+=f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(q)}" fill="#D98B35" opacity=".85"/>'
    b+=line(broth,3)
    # nori
    nd='M262 30L345 58L318 150L236 124Z'
    b+=inked(nd,'#2C3A2B')+line('M262 52L322 72M256 74L314 93M250 97L306 114',1.8,'#54684A')
    # egg halves
    def egg(x,y,rot):
        e=fill('M0-44C22-44 33-14 33 8C33 30 18 42 0 42C-18 42-33 30-33 8C-33-14-22-44 0-44Z','#B9773A')
        e+=fill('M0-38C18-38 27-12 27 8C27 26 15 36 0 36C-15 36-27 26-27 8C-27-12-18-38 0-38Z',CREAM)
        e+=line('M0-44C22-44 33-14 33 8C33 30 18 42 0 42C-18 42-33 30-33 8C-33-14-22-44 0-44Z')
        e+=fill(blob(R,1,9,17,17,.03),'#EE8A1D')+line(blob(R,0,8,17,17,.03),2.2)+line('M-9 4Q-6-3 2-3',3,'#FFD37A')
        return group(e,f'translate({x} {y}) rotate({rot})')
    b+=egg(170,132,-24)+egg(222,116,12)
    # scallion
    for _ in range(17):
        x,y=R.gauss(292,22),R.gauss(222,22);r=R.uniform(6,8.5)
        b+=fill(blob(R,x,y,r,r*.85,.08,n=9),'#A9BD62')+line(blob(R,x,y,r,r*.85,.08,n=9),2)+f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r*.38)}" fill="{CREAM}" stroke="{LEAF}" stroke-width="1.4"/>'
    # chopsticks
    for x0,x1 in((402,430),(424,450)):
        d=f'M{x0} 28L{x0+9} 28L{x1+3} 338L{x1-3} 338Z'
        b+=fill(d,'#000','opacity=".2" transform="translate(7 7)"')+inked(d,'#7A2B1B',3,1.5,1.5)+line(f'M{x0+2} 52L{x0+10} 52M{x0+2} 60L{x0+11} 60',2.4,AMB)
    save('quick-shoyu-ramen-japanese-soy-sauce-ramen','Bowl of shoyu ramen with a halved egg, nori and scallions','#93A268',b,f'<clipPath id="br"><path d="{broth}"/></clipPath>')

def naan():
    R=random.Random(11);cx,cy=205,182
    h='M340 158C400 152 500 158 620 154L620 210C500 206 400 212 340 206Z'
    b=fill(blob(R,cx+10,cy+12,160,158),'#000','opacity=".25"')
    b+=inked(h,'#2B2723')+line('M400 171C450 169 530 170 620 169',2,'#5A5249')
    b+=inked(blob(R,cx,cy,158,156,.006),'#2B2723')+line(blob(R,cx,cy,143,141,.006),2.4,'#5A5249')
    def bread(pts,seed,spots,avoid=None):
        Q=random.Random(seed);d=curve(pts,True);cid=f'n{seed}'
        s=fill(d,'#000','opacity=".35" transform="translate(6 8)"')+fill(d,'#EDC27A','transform="translate(2 2)"')
        mx=sum(p[0] for p in pts)/len(pts);my=sum(p[1] for p in pts)/len(pts)
        inner=[(mx+(x-mx)*.86,my+(y-my)*.84) for x,y in pts]
        s+=fill(curve(inner,True),'#F5DA9E')
        t=''
        for x,y,r in spots:
            a=Q.uniform(0,180)
            t+=fill(blob(Q,x,y,r*1.25,r,.12,a,10),'#D08A3C')+fill(blob(Q,x+1,y+1,r*.86,r*.66,.18,a,9),'#7A3F1B')
            if r>10:t+=fill(blob(Q,x+2,y+2,r*.45,r*.34,.2,a,8),'#33200F')
            t+=line(f'M{f(x-r*1.3)} {f(y-r*.5)}Q{f(x-r*.6)} {f(y-r*1.35)} {f(x+r*.5)} {f(y-r*1.25)}',2,'#FFF3CF')
        return s+t+line(d,3.8)
    back=[(118,92),(170,66),(238,62),(300,86),(326,132),(312,184),(256,208),(180,206),(116,176),(96,130)]
    b+=bread(back,1,[(255,88,9),(294,122,14),(150,96,11),(205,80,7),(306,160,8)])
    front=[(66,236),(88,188),(138,160),(200,150),(262,160),(312,190),(334,226),(314,256),(258,284),(190,298),(122,288),(80,266)]
    b+=bread(front,2,[(130,200,15),(190,184,8),(238,205,18),(292,222,11),(170,246,17),(110,248,8),(232,262,11),(208,226,6),(276,254,6),(152,276,6)])
    for _ in range(17):  # garlic
        x,y=R.uniform(108,298),R.uniform(180,270)
        d=blob(R,x,y,5.5,3.6,.2,R.uniform(0,180),7);b+=fill(d,CREAM)+line(d,1.7)
    for x,y,s,r in((150,222,1.1,-30),(212,196,.95,40),(262,234,1.15,15),(196,276,.95,-70),(118,222,.75,80),(280,196,.75,-15),(262,112,.9,30),(190,108,1,-40)):
        b+=leaf(R,x,y,s,r)
    # loose garlic cloves + leaf on the counter
    for x,y,r in((410,272,-20),(440,300,50)):
        d='M0-20C10-14 17 0 13 12C9 20-9 20-13 12C-17 0-8-12 0-20Z'
        b+=group(fill(d,'#000','opacity=".22" transform="translate(5 5)"')+inked(d,CREAM,3,1.5,1.5)+line('M0-14Q-7 0-4 12',1.8,'#B79C78'),f'translate({x} {y}) rotate({r})')
    b+=leaf(R,408,82,1.7,25)+leaf(R,440,104,1.2,80)
    save('garlic-naan','Blistered garlic naan with cilantro in a cast-iron skillet','#CB4A30',b)

def birria():
    R=random.Random(7)
    b=fill(blob(R,184,196,172,146),'#000','opacity=".2"')+inked(blob(R,176,186,170,144,.006),CREAM)+line(blob(R,176,186,150,125,.006),2.2,'#B9A98A')
    def taco(seed):
        Q=random.Random(seed);s=''
        # back shell, filling, front shell
        back='M-112 34C-114-34-62-88 2-88C66-88 114-34 112 34Z'
        s+=fill(back,'#000','opacity=".25" transform="translate(5 9)"')+inked(back,'#C9692A')
        for i in range(64):
            a=math.pi*(1.1+.8*i/63);r0=Q.uniform(70,80);r1=Q.uniform(84,103)
            x,y=r0*1.18*math.cos(a),30+r0*1.28*math.sin(a);a2=a+Q.uniform(-.16,.16)
            X,Y=r1*1.14*math.cos(a2),30+r1*1.2*math.sin(a2)
            d=f'M{f(x)} {f(y)}Q{f((x+X)/2+Q.uniform(-8,8))} {f((y+Y)/2+Q.uniform(-8,8))} {f(X)} {f(Y)}'
            s+=line(d,9,'#3A150B')+line(d,5.8,Q.choice(['#8A3417','#A3441F','#74290F']))
        for i in range(12):
            a=math.pi*(1.1+.8*i/11);r=Q.uniform(84,97);x,y=r*1.14*math.cos(a),30+r*1.18*math.sin(a)
            if i%3==1:s+=leaf(Q,x,y,.75,Q.uniform(-60,60))
            else:s+=f'<rect x="-4" y="-4" width="8" height="8" rx="1.5" fill="{CREAM}" stroke="{INK}" stroke-width="1.7" transform="translate({f(x)} {f(y)}) rotate({f(Q.uniform(0,90))})"/>'
        front='M-114 40C-116-20-66-66 0-66C66-66 116-20 114 40C70 47-70 47-114 40Z'
        s+=fill(front,'#E08A38')+fill('M-104 34C-104-14-60-54 0-54C30-54 58-45 78-28C40-38-10-36-46-14C-72 2-88 18-104 34Z','#EFA955')
        for x,y,r in((-62,14,11),(-20,-24,9),(28,6,13),(72,18,9),(-22,26,7),(58,-24,7),(-84,28,5),(4,-46,5)):
            s+=fill(blob(Q,x,y,r*1.4,r,.14,Q.uniform(-30,30),10),'#A9441B')+fill(blob(Q,x+1,y+1,r*.8,r*.5,.2,0,8),'#6B2610')
        return s+line(front,3.8)
    b+=group(taco(1),'translate(196 146) rotate(-9) scale(.9)')
    b+=group(taco(2),'translate(170 236) rotate(-5) scale(.95)')
    # consomme
    cx,cy=386,120
    b+=fill(blob(R,cx+8,cy+10,80,78),'#000','opacity=".24"')+inked(blob(R,cx,cy,79,77,.008),'#3F5B50')+inked(blob(R,cx,cy,64,62,.008),'#A8200F',3,0,0)
    b+=line(f'M{cx-48} {cy-12}Q{cx-38} {cy-44} {cx-6} {cy-50}',4,'#E8644A')
    for _ in range(13):
        a=R.uniform(0,6.28);r=R.uniform(8,50);q=R.uniform(3,7)
        b+=f'<circle cx="{f(cx+r*math.cos(a))}" cy="{f(cy+r*math.sin(a))}" r="{f(q)}" fill="#E0702C" opacity=".8"/>'
    for x,y in((372,112),(398,134),(386,146),(412,108),(366,136)):
        b+=f'<rect x="-4.5" y="-4.5" width="9" height="9" rx="1.5" fill="{CREAM}" stroke="{INK}" stroke-width="1.8" transform="translate({x} {y}) rotate({R.randint(0,90)})"/>'
    b+=leaf(R,394,104,1.1,20)+leaf(R,378,130,.95,-50)
    # lime wedges
    for x,y,r in((390,262,-18),(430,306,24)):
        w='M-38-8C-34 26 34 26 38-8Z'
        g=fill(w,'#000','opacity=".22" transform="translate(5 6)"')+fill(w,OL)+fill('M-31-7C-26 17 26 17 31-7Z','#C3CF70')+line('M0-7L0 11M-3-7L-17 7M3-7L17 7',2.4,CREAM)+line(w,3.4)
        b+=group(g,f'translate({x} {y}) rotate({r})')
    save('beef-birria','Two beef birria tacos with a cup of red chile consomme and lime',AMB,b)

def maitai():
    R=random.Random(3)
    b=fill('M-120 286C60 280 400 292 600 284L600 360L-120 360Z','#24423B')
    b+=fill(blob(R,262,318,128,17,.02),'#000','opacity=".3"')
    # mint behind the glass
    def mint(x,y,s,rot):
        d='M0 0C-20-10-24-36 0-60C24-36 20-10 0 0Z'
        g=fill(d,'#7FA04A')+line(d,3)+line('M0-3L0-50M0-14L-11-24M0-14L11-24M0-27L-10-37M0-27L10-37',1.8,'#3B5426')
        return group(g,f'translate({x} {y}) rotate({rot}) scale({s})')
    b+=line('M204 150C200 120 194 104 186 86',5,LEAF)
    for m in((190,96,1.05,-78),(190,98,1.05,62),(188,88,1.15,-34),(187,88,1.15,26),(186,84,1.05,-4)): b+=mint(*m)
    glass='M136 108L344 108L326 306C324 316 316 320 308 320L172 320C164 320 156 316 154 306Z'
    liq='M142 136L338 136L324 298C323 303 319 306 314 306L166 306C161 306 157 303 156 298Z'
    b+=fill(glass,'#DCE6D2','opacity=".28"')+fill(liq,'#E8912B')
    b+=fill('M142 136L338 136L333 190C300 204 282 182 250 194C216 206 190 184 147 196Z','#6B2713')
    b+=fill('M147 196C190 184 216 206 250 194C282 182 300 204 333 190L331 214C300 224 270 206 240 216C206 226 180 208 149 218Z','#B4531D')
    ice=''
    for x,y,s,r in((178,160,44,14),(236,150,46,-12),(296,164,44,20),(204,214,42,-20),(268,218,46,10),(182,262,36,8),(306,258,34,-14),(238,272,38,24)):
        h=s/2
        ice+=group(f'<rect x="{-h}" y="{-h}" width="{s}" height="{s}" rx="7" fill="{CREAM}" fill-opacity=".34" stroke="{CREAM}" stroke-width="2.6"/>'+line(f'M{-h+8} {h-14}L{-h+8} {-h+9}L{h-18} {-h+9}',3,'#FFFBEF'),f'translate({x} {y}) rotate({r})')
    b+=f'<g clip-path="url(#lq)">{ice}</g>'
    for x,y in((190,124),(248,121),(300,126)):
        d=blob(R,x,y,29,17,.09,R.uniform(-12,12),8);b+=fill(d,'#E9EBDD')+line(d,2.8)+line(f'M{x-14} {y-3}Q{x-6} {y-10} {x+6} {y-9}',2.4,'#fff')
    b+=line('M142 136L338 136',2.4)+line(glass,4.2)+line('M156 148L167 282',5,'#FFFBEF','opacity=".75"')
    b+=limewheel(334,104,47,12)
    # spent lime half on the bar
    b+=fill('M64 300A34 34 0 0 0 132 300Z','#000','opacity=".25" transform="translate(5 5)"')+inked('M64 296A34 32 0 0 0 132 296Z',OL,3.2,1,1)+f'<ellipse cx="98" cy="296" rx="34" ry="11" fill="#C3CF70" stroke="{INK}" stroke-width="3.2"/>'+line('M98 296L74 291M98 296L120 290M98 296L82 303M98 296L116 303',2,CREAM)
    save('mai-tai','Mai tai over ice with a dark rum float, lime wheel and mint','#47736A',b,f'<clipPath id="lq"><path d="{liq}"/></clipPath>')

# ---- shared pieces for the bowls, boards and sandwiches below ----

def shadow(d,dx=8,dy=10,o='.22'): return fill(d,'#000',f'opacity="{o}" transform="translate({dx} {dy})"')
def at(s,x,y,rot=0,k=1): return group(s,f'translate({f(x)} {f(y)}) rotate({f(rot)}) scale({k})')
def strands(R,pts,k,gap,amp,c='#F2D08A',edge='#6B3413',w=6.4):
    s=''
    for j in range(k):
        o=(j-(k-1)/2)*gap;q=[]
        for i,(x,y) in enumerate(pts):
            (x0,y0),(x1,y1)=pts[max(0,i-1)],pts[min(len(pts)-1,i+1)]
            L=math.hypot(x1-x0,y1-y0) or 1;v=o+R.uniform(-amp,amp)
            q.append((x-(y1-y0)/L*v,y+(x1-x0)/L*v))
        d=curve(q);s+=line(d,w+3.1,edge)+line(d,w,c)
    return s
def scatter(R,n,gap,inside,box):   # up to n points, none closer than gap
    p=[]
    for _ in range(n*40):
        x,y=R.uniform(box[0],box[2]),R.uniform(box[1],box[3])
        if inside(x,y) and all((x-a)**2+(y-b)**2>gap*gap for a,b in p):
            p.append((x,y))
            if len(p)==n: break
    return p
def disc(cx,cy,r): return lambda x,y:(x-cx)**2+(y-cy)**2<r*r
def bowl(R,cx,cy,r,rim,inner,wall=22):
    o=blob(R,cx,cy,r,r*.985,.006);i=blob(R,cx,cy,r-wall,(r-wall)*.985,.006)
    return shadow(o)+inked(o,rim)+line(blob(R,cx,cy,r-7,(r-7)*.985,.005),2,CREAM,'opacity=".55"')+fill(i,inner)+line(i,3),i
def dice(R,x,y,s,c,w=1.8):
    return f'<rect x="{f(-s/2)}" y="{f(-s/2)}" width="{f(s)}" height="{f(s)}" rx="{f(s*.18)}" fill="{c}" stroke="{INK}" stroke-width="{w}" transform="translate({f(x)} {f(y)}) rotate({R.randint(0,89)})"/>'
def ring(R,x,y,r,c,hole):
    d=blob(R,x,y,r,r*.92,.05,n=10)
    return fill(d,c)+line(d,2.2)+f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r*.55)}" fill="{hole}" stroke="{INK}" stroke-width="1.3"/>'
def limewedge(x,y,rot,k=1,rind=OL,flesh='#C3CF70'):
    w='M-38-8C-34 26 34 26 38-8Z'
    return at(shadow(w,5,6)+fill(w,rind)+fill('M-31-7C-26 17 26 17 31-7Z',flesh)+line('M0-7L0 11M-3-7L-17 7M3-7L17 7',2.4,CREAM)+line(w,3.4),x,y,rot,k)
def basil(x,y,rot,k=1):
    d='M0 24C-20 14-20-14 0-26C20-14 20 14 0 24Z'
    return at(fill(d,'#5E8A3A')+line(d,3)+line('M0 22Q3 0 0-18M1 8L-9 1M1 8L10 0M1-4L-8-10M1-4L8-11',1.8,'#36521F'),x,y,rot,k)
def squiggle(x0,x1,y0,y1,n):       # back-and-forth sauce drizzle
    return curve([(x0+(x1-x0)*i/(n-1),y0 if i%2 else y1) for i in range(n)])

def tandoori():
    R=random.Random(21);cx,cy=214,180
    o=blob(R,cx,cy,164,161,.005);i=blob(R,cx,cy,146,143,.005)
    b=shadow(o)+inked(o,'#38322D')+fill(i,'#1D1815')
    for x,y in scatter(R,60,30,disc(cx,cy,132),(70,40,360,320)):
        q=R.uniform(11,17);b+=fill(blob(R,x,y,q,q*.8,.14,R.uniform(0,90),8),R.choice(['#3B2A22','#54301F','#D4501E','#EE8A1D']))
    g=''.join(f'M{x} 20L{x} 340' for x in range(82,350,19))
    b+=f'<g clip-path="url(#gr)">{line(g,6,"#12100E")}{line(g,2.6,"#9A948A")}{line("M50 122L380 122M50 244L380 244",7,"#12100E")}{line("M50 122L380 122M50 244L380 244",3.4,"#9A948A")}</g>'+line(i,3)
    def leg(k):
        Q=random.Random(k);m='M-12-64C32-70 56-22 42 14C32 40 14 46 9 64L-9 64C-14 46-46 38-48 4C-50-30-38-60-12-64Z'
        bone='M-7 58L-7 86C-19 88-17 104-5 101C-2 108 10 107 10 99C20 98 18 86 7 86L7 58Z'
        s=shadow(m,6,8,'.4')+shadow(bone,6,8,'.4')+inked(bone,CREAM,3.4,1,1)+fill(m,'#C23A17')+fill('M-14-56C16-62 34-34 28-8C18-30-14-34-38-10C-40-34-32-54-14-56Z','#E4602A')
        for x,y,r in((-28,18,8),(26,10,9),(-4,38,8),(8,-50,7)): s+=fill(blob(Q,x,y,r*1.4,r*.8,.2,Q.uniform(-40,40),9),'#5E1A0C')
        s+=line('M-30-26Q-8-14 18-26M-34 0Q-8 12 28-2M-22 24Q0 33 22 22',6,'#4A140A')+line('M-28-29Q-8-18 15-29M-31-3Q-8 8 25-5',2,'#F39A5C')
        return s+line(m,3.8)
    b+=at(leg(1),150,128,24,.98)+at(leg(2),268,120,-22,.98)+at(leg(3),206,226,68,.98)
    for x,y,s,r in((150,112,1,-20),(276,104,1,30),(226,214,1.05,50),(322,236,1.1,-50),(112,262,1,80)): b+=leaf(R,x,y,s,r)
    # lemon half and wedge beside the grill
    d=blob(R,424,120,36,35,.02);b+=shadow(d,6,7)+fill(d,'#E9B92F')+fill(blob(R,424,120,30,29,.01),'#FBF0C4')
    for k in range(8):
        a=math.radians(45*k+5);c=math.radians(45*k+40)
        b+=f'<path d="M424 120L{f(424+26*math.cos(a))} {f(120+26*math.sin(a))}A26 26 0 0 1 {f(424+26*math.cos(c))} {f(120+26*math.sin(c))}Z" fill="#F3CF4A"/>'
    b+=line(d,3.4)+limewedge(430,214,-28,1,'#E9B92F','#F3CF4A')+leaf(R,426,290,1.7,30)
    save('grilled-tandoori-chicken','Charred tandoori chicken legs on a charcoal grill with lemon','#7FA39A',b,f'<clipPath id="gr"><path d="{i}"/></clipPath>')

def pastrami():
    R=random.Random(22)
    b=fill('M-120 276C60 270 400 282 600 274L600 360L-120 360Z','#A93A28')
    b+=fill(blob(R,214,302,184,20,.01),'#000','opacity=".25"')
    pl='M36 288L392 288C380 312 350 318 320 318L108 318C78 318 48 312 36 288Z'
    b+=inked(pl,CREAM)+line('M62 300Q210 308 366 300',2,'#B9A98A')
    def slab(y,h,top):
        t=f'M82 {y+h}C72 {y+h-10} 74 {y+14} 92 {y+6}C130 {y-(20 if top else 4)} 300 {y-(20 if top else 4)} 338 {y+6}C356 {y+14} 356 {y+h-10} 348 {y+h}C290 {y+h+5} 140 {y+h+5} 82 {y+h}Z'
        s=fill(t,'#7A4522')
        s+=fill(f'M92 {y+h-6}C84 {y+h-12} 86 {y+18} 100 {y+13}C136 {y-(10 if top else -4)} 296 {y-(10 if top else -4)} 330 {y+13}C344 {y+18} 344 {y+h-12} 338 {y+h-6}C286 {y+h-2} 144 {y+h-2} 92 {y+h-6}Z','#D8AF77')
        for _ in range(26):
            x=R.uniform(108,322);v=R.uniform(y+15,y+h-10);a=R.uniform(0,3)
            s+=line(f'M{f(x)} {f(v)}l{f(4*math.cos(a))} {f(4*math.sin(a))}',2.4,'#7A4522')
        return s+line(t,3.8)
    b+=slab(250,40,False)
    def meat(y,i):
        x0,x1=70+R.uniform(-8,10),360+R.uniform(-10,8);n=7
        up=[(x0+(x1-x0)*k/n,y+R.uniform(-5,4)) for k in range(n+1)];lo=[(x,v+25+R.uniform(-3,3)) for x,v in up]
        d=curve([(x0-5,y+12)]+up+[(x1+5,y+12)]+lo[::-1],True)
        s=fill(d,['#C9594A','#B8483C','#D4705F'][i%3])
        s+=line(curve([(x,v+9) for x,v in up[1:-1]]),2.6,'#EBA494')+line(curve([(x,v+17) for x,v in up[2:-1]]),2,'#8E2F28')
        for x,sg in((x0,1),(x1,-1)):      # pepper and coriander bark
            s+=fill(blob(R,x+sg*3,y+12,9,13,.12,n=9),'#2E1D16')
            for _ in range(4): s+=f'<circle cx="{f(x+sg*R.uniform(-3,9))}" cy="{f(y+R.uniform(4,21))}" r="1.9" fill="#C79A5A"/>'
        return s+line(d,3.2)
    for i,y in enumerate((228,209,190,171,152,133,115)): b+=meat(y,i)
    ms='M92 116C140 106 290 106 338 116C340 124 330 126 324 134C318 128 300 124 290 126C282 140 272 134 268 125C230 122 190 122 172 126C166 138 154 136 150 126C130 124 110 128 104 130C96 128 90 122 92 116Z'
    b+=fill(ms,'#D9981E')+line(ms,2.8)+slab(74,44,True)
    # mustard pot and knife
    j='M398 214L462 214L458 292C456 302 404 302 402 292Z'
    b+=line('M446 206L470 128',9,INK)+line('M446 206L470 128',4.5,'#C9CCC4')
    b+=fill(blob(R,436,298,40,9,.02),'#000','opacity=".25"')+inked(j,'#E8DFC9')+fill('M401 236L460 236L458 272L403 272Z','#3F5B50')+line('M412 247L448 247M416 260L444 260',3,CREAM)
    e=blob(R,430,213,33,10,.02);b+=fill(e,'#D9981E')+line(e,3.4)+line('M412 212Q428 205 446 211',2.4,'#F2C65A')
    save('pastrami-on-rye','Hot pastrami piled high on caraway rye with a pot of mustard','#E2B94F',b)

def katsu():
    R=random.Random(23)
    p=blob(R,206,186,178,140,.006);b=shadow(p)+inked(p,CREAM)+line(blob(R,206,186,156,120,.006),2.2,'#B9A98A')
    s='';w=42
    for i,(h,dy) in enumerate(((104,6),(136,-2),(150,-6),(152,-3),(142,4),(112,10))):
        x=-141+i*(w+5);y0=-h/2+dy;y1=h/2+dy;q=17 if i in(0,5) else 9
        l,r=(26 if i==0 else q),(26 if i==5 else q)
        d=curve([(x+l*.4,y0+l*.5),(x+w*.5,y0-2+R.uniform(-2,2)),(x+w-r*.4,y0+r*.5),(x+w+1,(y0+y1)/2-h*.2),(x+w,(y0+y1)/2+h*.2),(x+w-r*.4,y1-r*.5),(x+w*.5,y1+2),(x+l*.4,y1-l*.5),(x,(y0+y1)/2+h*.2),(x-1,(y0+y1)/2-h*.2)],True)
        s+=shadow(d,5,8,'.28')+fill(d,'#D9862B')
        for _ in range(30):
            a,c=x+R.uniform(6,w-(15 if i<5 else 7)),R.uniform(y0+11,y1-11);t=R.uniform(0,3.1);k=R.uniform(3,6)
            s+=line(f'M{f(a)} {f(c)}l{f(k*math.cos(t))} {f(k*math.sin(t))}',3,R.choice(['#F3BE62','#F7D085','#A9581A']))
        if i<5:                            # cut face shows the white meat
            e=curve([(x+w-10,y0+15),(x+w-3,y0+17),(x+w-2,(y0+y1)/2),(x+w-3,y1-17),(x+w-10,y1-15),(x+w-8,(y0+y1)/2)],True)
            s+=fill(e,'#FBEBD0')+line(e,1.6,'#A9581A')
        s+=line(d,3.6)
    z=squiggle(-128,128,-34,34,13)
    s+=line(z,12,INK)+line(z,7.5,'#5A2415')+line(z,1.8,'#B5694A','transform="translate(-1.5 -1.5)"')
    b+=at(s,206,186,-12)
    o=blob(R,412,104,54,52,.01);i=blob(R,412,104,40,38,.01)
    b+=shadow(o)+inked(o,'#C7301C')+fill(i,'#4A1C10')+line(i,3)+line('M386 96Q392 78 412 75',4,'#A35C40')
    # a slice of the white bread that becomes the panko, with crumbs
    d='M-42-22C-52-42-30-52 0-50C30-52 52-42 42-22L40 36C40 44 34 46 28 46L-28 46C-34 46-40 44-40 36Z'
    g=shadow(d,6,8)+fill(d,'#C98A45')+fill('M-34-22C-42-36-24-43 0-42C24-43 42-36 34-22L32 32C32 37 29 38 25 38L-25 38C-29 38-32 37-32 32Z','#FBF0D6')
    for x,y in scatter(R,14,14,lambda x,y:abs(x)<26 and -34<y<31,(-26,-34,26,31)): g+=fill(blob(R,x,y,3.4,2.4,.2,R.uniform(0,90),7),'#E6D0A2')
    b+=at(g+line(d,3.6),424,236,14)
    for x,y in((374,306),(392,316),(412,306),(436,318),(456,304),(386,292)): c=blob(R,x,y,5.5,4,.2,R.uniform(0,90),7);b+=fill(c,'#FBF0D6')+line(c,1.9)
    save('chicken-katsu-japanese-breaded-chicken-cutlet','Sliced golden chicken katsu with tonkatsu sauce','#3F6C78',b)

def pizza():
    R=random.Random(24);cx,cy=212,180
    h='M340 152C420 158 520 160 620 160L620 202C520 202 420 204 340 210Z';bd=blob(R,cx,cy,170,166,.004)
    b=shadow(h)+shadow(bd)+inked(h,'#B97A3E')+inked(bd,'#B97A3E')
    for y in(62,104,262,304): b+=line(f'M{f(cx-math.sqrt(165**2-(y-cy)**2)+8)} {y}Q{cx} {y+5} {f(cx+math.sqrt(165**2-(y-cy)**2)-8)} {y-2}',2,'#8E5829')
    b+=line('M380 182Q480 178 620 182',2,'#8E5829')
    c=blob(R,cx,cy,148,145,.022,n=20)
    b+=shadow(c,5,7,'.3')+fill(c,'#E9B968')+line(blob(R,cx-2,cy-3,137,134,.012),7,'#F7DA9C')
    for k in range(46):
        a=2*math.pi*k/46+R.uniform(-.05,.05);r=R.uniform(126,143);q=R.choice([3,4,5,6,8,10])
        x,y=cx+r*math.cos(a),cy+r*.98*math.sin(a);rot=math.degrees(a)+90
        b+=fill(blob(R,x,y,q*1.25,q*.8,.15,rot,8),'#8A4A1D')
        if q>4: b+=fill(blob(R,x,y,q*.8,q*.5,.18,rot,7),'#2A1A10')
    b+=line(c,3.8);s=blob(R,cx,cy,117,114,.03,n=18)
    b+=fill(s,'#C9311A')+fill(blob(R,cx-6,cy-6,98,94,.05,n=14),'#DB4826')+line(s,2.6,'#7E1C0E')
    for x,y,r in((160,122,24),(236,104,21),(284,158,25),(208,178,27),(140,196,22),(180,252,25),(252,242,26),(298,218,14),(114,150,13)):
        d=blob(R,x,y,r*1.2,r*.92,.1,R.uniform(0,180),9);b+=fill(d,'#FBF3DF')+fill(blob(R,x+3,y+4,r*.6,r*.4,.15,20,8),'#EFDCB4')+line(d,2.8)
        if r>20: b+=fill(blob(R,x+r*.4,y-r*.3,4.5,3.4,.2,n=7),'#C08436')
    for a in((196,136,30,.95),(246,194,-60,1.05),(148,232,80,.95),(256,136,110,.8),(214,222,10,.85)): b+=basil(*a)
    for x,y in scatter(R,16,20,disc(cx,cy,100),(100,80,320,290)): b+=f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R.uniform(2,4.2))}" fill="#F0B23E" opacity=".9"/>'
    b+=basil(420,86,40,1.3)+basil(452,104,100,1.05)
    for x,y,r in((424,268,27),(462,300,22)):
        d=blob(R,x,y,r,r*.96,.02);b+=shadow(d,5,6)+inked(d,'#CF3A20',3.4,1,1)+line(f'M{x-r*.55:.0f} {y-r*.2:.0f}Q{x-r*.4:.0f} {y-r*.6:.0f} {x} {y-r*.62:.0f}',3,'#F2907A')+fill(f'M{x} {y}l-9-7l8 2l3-10l2 10l9-1l-8 6l4 8l-9-5l-7 5Z',LEAF)
    save('neapolitan-pizza','Neapolitan margherita pizza with charred crust and basil on a wooden peel','#6F8F72',b)

def chickensandwich():
    R=random.Random(25)
    b=fill('M-120 284C60 278 400 290 600 282L600 360L-120 360Z','#F0DDB8')+line('M-120 284C60 278 400 290 600 282',3)
    b+=fill(blob(R,204,316,176,16,.01),'#000','opacity=".22"')
    lo='M66 262C62 300 84 316 120 317L288 317C326 316 346 300 342 262Z'
    b+=inked(lo,'#D98C3A')+fill('M70 262L338 262L338 274C260 282 150 282 70 274Z','#F6DFAE')+line('M70 275C150 283 260 283 338 275',2,'#A9601F')
    for x,r in((116,-6),(204,3),(290,8)):
        d='M-42 0C-40-13 40-13 42 0C40 13-40 13-42 0Z'
        b+=at(fill(d,'#8FA341')+line('M-28-2L-12 3M-4-4L10 2M18-3L28 2',2.4,'#C9D27F')+line(d,3.2),x,256,r)
    n=24;pt=[]
    for k in range(n):
        a=2*math.pi*k/n;q=1+R.uniform(-.06,.06);pt.append((204+178*q*abs(math.cos(a))**.7*(1 if math.cos(a)>0 else -1),212+43*q*abs(math.sin(a))**.8*(1 if math.sin(a)>0 else -1)))
    d=curve(pt,True);b+=fill(d,'#C9702A')
    for x,y in scatter(R,62,17,lambda x,y:((x-204)/160)**2+((y-212)/34)**2<1,(40,170,370,250)):
        q=R.uniform(5,10);b+=fill(blob(R,x,y,q*1.3,q*.8,.2,R.uniform(-30,30),8),R.choice(['#E39A45','#EDB25F','#A5521C','#DB8736']))
    for x,y in scatter(R,16,34,lambda x,y:((x-204)/150)**2+((y-212)/30)**2<1,(40,170,370,250)): b+=line(f'M{f(x-7)} {f(y+3)}Q{f(x)} {f(y-6)} {f(x+8)} {f(y+1)}',2.2,'#6E3312')
    b+=line(d,3.8)
    t='M58 178C46 96 118 50 204 50C290 50 362 96 350 178C348 190 330 192 318 190C250 183 160 183 90 190C76 192 60 190 58 178Z'
    b+=inked(t,'#D98C3A')+fill('M70 150C74 92 136 62 204 62C262 62 304 84 322 114C262 84 128 90 86 160C78 168 70 162 70 150Z','#EFAF55')
    b+=line('M112 104Q136 80 172 74',8,'#FBE0A8')+line('M190 70L200 69',8,'#FBE0A8')+line('M66 178C150 168 260 168 342 178',2.2,'#A9601F')
    c='M394 246L466 246L456 306C452 316 408 316 404 306Z'
    b+=fill(blob(R,434,313,40,9,.02),'#000','opacity=".22"')+inked(c,CREAM)+line('M410 262L415 300M430 264L430 304M450 262L445 300',2,'#C9B68F')
    e=blob(R,430,246,37,11,.01);b+=fill(e,'#E08A2A')+line(e,3.4)+line('M410 245Q428 237 448 243',2.6,'#F7C06C')
    save('chick-fil-a-chicken-sandwich','Fried chicken sandwich on a brioche bun with pickles and a cup of sauce','#C9583F',b)

def mussels():
    R=random.Random(26);cx,cy=200,180
    o,i=bowl(R,cx,cy,162,'#F2E8D2','#DDA24C',24);b=o+line(blob(R,cx,cy,158,155.6,.004),4,'#34506E')
    def mussel(k):
        Q=random.Random(k)
        up='M0 40C-28 34-34-2-20-28C-12-42 6-46 14-34C30-10 24 32 0 40Z'
        s=''
        for ox,rot,inside in((-15,-20,0),(13,16,1)):
            g=shadow(up,4,6,'.3')+fill(up,'#26334B')+line('M-22-8C-12-30 4-34 12-24M-24 8C-12-14 6-20 18-6',2,'#5B7396')
            if inside:
                n='M0 34C-22 28-27-2-15-24C-9-35 4-38 10-28C23-8 19 27 0 34Z'
                m='M0 27C-15 22-19 0-9-15C-4-23 5-21 9-13C17 2 13 23 0 27Z'
                g+=fill(n,'#B9C6D3')+fill(m,'#E98A2E')+fill('M-6 14C-12 2-6-12 0-14C-2-4 0 6-6 14Z','#F8BB6B')+line(m,2.4)+line('M4-10Q9 4 3 18',2,'#A9501A')
            s+=at(g+line(up,3.4),ox,0,rot)
        return s
    pts=[(126,96,-30),(200,80,10),(272,104,45),(300,172,80),(98,168,-75),(272,240,130),(120,238,-120),(196,276,178),(172,160,-15),(228,190,50)]
    b+=''.join(at(mussel(n),x,y,r,.98) for n,(x,y,r) in enumerate(pts))
    for x,y in scatter(R,15,34,disc(cx,cy,118),(70,60,330,300)): b+=leaf(R,x,y,R.uniform(.6,.85),R.uniform(0,360))
    for x,y in scatter(R,14,30,disc(cx,cy,122),(70,60,330,300)): d=blob(R,x,y,5,3.4,.2,R.uniform(0,180),7);b+=fill(d,CREAM)+line(d,1.6)
    for x,y,r in((424,112,24),(432,206,-14)):      # baguette
        d='M-44-6C-46-32-20-42 2-41C28-40 46-28 44-4C43 24 22 38-2 37C-26 36-42 22-44-6Z'
        g=shadow(d,6,8)+fill(d,'#B8702C')+fill('M-35-5C-36-26-16-33 2-33C22-32 36-22 35-3C34 18 18 29-2 29C-20 28-33 17-35-5Z','#F8E3B4')
        for x1,y1 in scatter(R,13,11,disc(0,-1,25),(-28,-26,28,24)): g+=fill(blob(R,x1,y1,3.6,2.6,.2,R.uniform(0,90),7),'#DDB878')
        b+=at(g+line(d,3.6),x,y,r)
    b+=limewedge(430,298,-16,1,'#E9B92F','#F3CF4A')
    save('white-wine-steamed-mussels','Bowl of steamed mussels in white wine broth with parsley and baguette','#C96F4A',b)

def banhmi():
    R=random.Random(27)
    lower='M-196 36C-206 70-180 92-140 95C-50 101 60 101 142 94C182 90 204 68 194 34C100 46-100 48-196 36Z'
    upper='M-200 0C-212-42-172-70-130-76C-50-88 56-88 134-76C174-69 210-42 198 0C100 12-100 14-200 0Z'
    s=shadow(lower,8,12)+fill('M-196 36C-100 -10 100 -12 194 34L198-16L-200-16Z','#F6DFAE')+inked(lower,'#C9802F')
    s+=fill('M-188 38C-100 50 100 48 188 37L186 48C100 60-100 62-186 50Z','#F6DFAE')
    for x in range(-176,181,27):                       # cucumber
        d='M-24-5C-10-13 12-13 25-4C12 9-10 9-24-5Z';s+=at(fill(d,'#A8C06A')+line('M-18-5Q0-10 19-4',2.4,'#E3EBBC')+line(d,2.8),x,36+R.uniform(-3,3),R.uniform(-14,14))
    for x in(-128,-44,42,126):                         # halved meatballs
        d=blob(R,x,8,45,34,.03);s+=fill(d,'#8A4A24')+fill(blob(R,x-4,1,33,20,.05),'#A9632F')
        for _ in range(9): s+=fill(blob(R,x+R.uniform(-26,26),6+R.uniform(-17,17),3.8,2.6,.2,n=7),R.choice(['#5E2C12','#D29A5C','#5F7A35']))
        s+=line(d,3.4)
    for _ in range(58):                                # pickled carrot and daikon
        x,y=R.uniform(-178,178),R.uniform(-28,-12);a=R.uniform(-.9,.9);L=R.uniform(15,25)
        d=f'M{f(x-L*math.cos(a))} {f(y-L*math.sin(a))}Q{f(x)} {f(y+R.uniform(-11,11))} {f(x+L*math.cos(a))} {f(y+L*math.sin(a))}'
        s+=line(d,7.4)+line(d,4.4,R.choice(['#EE8A2B','#EE8A2B','#FBF5E4']))
    for x in(-168,-86,0,84,170): s+=ring(R,x,12+R.uniform(-5,5),12,'#5F8A37','#DCE5A8')
    for x in(-182,-72,-14,70,152): s+=leaf(R,x,R.uniform(20,28),1.05,R.uniform(120,240))
    s+='<g transform="translate(0 -20)">'+inked(upper,'#D9913B')+fill('M-186-14C-188-46-158-60-124-65C-50-76 50-76 122-66C60-60-100-54-160-10C-172-2-184-4-186-14Z','#EDB25A')
    for x in(-126,-62,4,70,130):
        c='M-26 9C-14-9 12-17 28-13C18 3-6 13-26 9Z';s+=at(fill(c,'#F9E2AE')+line(c,2.4,'#8E5320'),x,-46+abs(x)*.05,-4)
    s+=line(upper,3.8)+'</g>'
    b=at(s,238,184,-9,1.02)
    o=blob(R,66,302,42,38,.01);i=blob(R,66,302,31,27,.01);b+=shadow(o,6,7)+inked(o,CREAM)+fill(i,'#C9782C')+line(i,2.6)
    for x,y in scatter(R,9,11,disc(66,302,23),(40,276,92,328)): b+=f'<circle cx="{f(x)}" cy="{f(y)}" r="2.8" fill="#C7301C"/>'
    b+=limewedge(408,310,-14,1)+leaf(R,96,52,1.8,-30)+leaf(R,128,40,1.3,30)
    save('banh-mi-with-pork-meatballs','Banh mi baguette filled with pork meatballs, pickled carrot and daikon, and cilantro','#86AFA6',b)

def khaosoi():
    R=random.Random(28);cx,cy=220,182
    o,i=bowl(R,cx,cy,158,'#2F6B78','#E39A2A',22);n=''
    for k in range(10): n+=line(blob(R,cx+R.uniform(-30,30),cy+R.uniform(-30,30),R.uniform(88,118),R.uniform(88,116),.04),2,'#F3BE55')
    n+=strands(R,[(92,214),(140,238),(200,238),(262,262),(330,248)],7,9,1.6,'#F8DE98','#9A5A14')
    n+=strands(R,[(110,170),(140,215),(190,250),(230,300),(236,330)],6,9,1.6,'#F8DE98','#9A5A14')
    b=o+f'<g clip-path="url(#ks)">{n}</g>'+line(i,3)
    sw=[(150+(6+k*3.1)*math.cos(k*.62),112+(4+k*1.9)*math.sin(k*.62)) for k in range(15)]   # coconut milk swirl
    b+=line(curve(sw),5.5,CREAM,'opacity=".92"')
    c='M-13-38C-2-46 12-40 15-24C19-4 17 20 9 36C2 45-11 42-14 30C-19 8-19-20-13-38Z'       # sliced chicken, fanned
    for k in range(6):
        b+=at(shadow(c,4,4,'.3')+fill(c,'#F3D9AC')+fill('M-13-38C-2-46 12-40 15-24C17-12 18 0 16 10C10-4 6-22-13-38Z','#C27A35')+fill('M-13-38C-2-46 12-40 15-24C6-32-4-36-13-38Z','#7E431A')+line('M-6-14Q-2 6-5 26M3 0Q4 14 1 28',1.8,'#D2A66C')+line(c,3.3),112+k*23,206+k*7,-20+k*5,.98)
    nest=''                                           # crisp fried noodles on top
    for k in range(34):
        a=R.uniform(0,6.28);r=R.uniform(4,38);x,y=256+r*math.cos(a),142+r*math.sin(a);t=a+math.pi/2+R.uniform(-.8,.8);L=R.uniform(22,38)
        d=curve([(x-L*math.cos(t),y-L*math.sin(t)),(x-L*.3*math.cos(t)+R.uniform(-9,9),y-L*.3*math.sin(t)+R.uniform(-9,9)),(x+L*.4*math.cos(t)+R.uniform(-9,9),y+L*.4*math.sin(t)+R.uniform(-9,9)),(x+L*math.cos(t),y+L*math.sin(t))])
        nest+=line(d,8.6)+line(d,5.2,R.choice(['#D9862B','#E9A53F','#F0B95A']))
    b+=nest
    for x,y,r in((284,226,10),(306,206,60),(262,238,-40),(294,250,100)):
        b+=at(line('M-17 7C-13-13 13-13 17 7',9)+line('M-17 7C-13-13 13-13 17 7',5.4,'#A8456B')+line('M-12 3C-8-8 8-8 12 3',1.6,'#EBB6C8'),x,y,r)
    for x,y in((212,216),(238,268),(150,146),(222,104)): b+=ring(R,x,y,9.5,'#C7301C','#F6C9A4')
    b+=limewedge(424,110,-24,1.05)+limewedge(442,168,30,1)
    c='M-46 6C-30-14 14-20 40-8C48-4 48 4 40 6C14 4-14 12-46 6Z'
    b+=at(shadow(c,5,6)+inked(c,'#C7301C',3.4,1,1)+line('M42-2C52-6 58-14 60-22',6,INK)+line('M42-2C52-6 58-14 60-22',3,OL)+line('M-22-1Q4-11 28-7',2.8,'#F08A6C'),420,268,-32,1.05)
    save('khao-soi-soup','Khao soi coconut curry noodle soup with chicken and crisp noodles','#8A4458',b,f'<clipPath id="ks"><path d="{i}"/></clipPath>')

def halal():
    R=random.Random(29);cx,cy=206,180
    rim=[(cx+(163+(4 if k%2 else -4))*math.cos(2*math.pi*k/56),cy+(161+(4 if k%2 else -4))*math.sin(2*math.pi*k/56)) for k in range(56)]
    o=curve(rim,True);i=blob(R,cx,cy,142,140,.005)
    b=shadow(o)+inked(o,'#C9CEC9')
    b+=line(''.join(f'M{f(cx+146*math.cos(a))} {f(cy+144*math.sin(a))}L{f(cx+156*math.cos(a))} {f(cy+154*math.sin(a))}' for a in(2*math.pi*k/56 for k in range(56))),2,'#8D958F')
    b+=fill(i,'#E9B52F')
    g=''.join(f'<use href="#g" transform="translate({f(x)} {f(y)}) rotate({R.randint(0,179)})"/>' for x,y in scatter(R,190,11.5,disc(cx,cy,134),(66,40,346,320)))
    b+=g+line(i,3)
    # lettuce and tomato on the left, chicken on the right
    for x,y in scatter(R,30,21,lambda x,y:x<172 and (x-cx)**2+(y-cy)**2<122**2 and y<206,(80,60,175,210)):
        d=blob(R,x,y,17,12,.16,R.uniform(0,180),9);b+=fill(d,R.choice(['#9DBB55','#B8CE74','#86A646']))+line(d,2.4)+line(f'M{f(x-9)} {f(y+2)}Q{f(x)} {f(y-4)} {f(x+9)} {f(y)}',1.8,'#E4EDBE')
    for x,y in scatter(R,17,21,lambda x,y:x<205 and (x-cx)**2+(y-cy)**2<122**2 and y>214,(90,214,205,310)): b+=dice(R,x,y,19,R.choice(['#D8412A','#E4583C']),2.6)+f'<circle cx="{f(x)}" cy="{f(y)}" r="2.2" fill="#F6C98F"/>'
    for x,y in scatter(R,34,26,lambda x,y:x>194 and (x-cx)**2+(y-cy)**2<120**2 and y<262,(190,60,330,262)):
        d=blob(R,x,y,18,14,.13,R.uniform(0,180),8);b+=shadow(d,3,4,'.3')+fill(d,R.choice(['#B5652A','#C97A36','#A65722']))+fill(blob(R,x-3,y-4,9,5,.15,R.uniform(-30,30),7),'#E3A35C')+line(f'M{f(x-6)} {f(y+6)}l11-3',2.6,'#5A2A10')+line(d,2.9)
    for z,c,h,w in((squiggle(88,322,124,236,12),'#FBF6E8','#fff',10),(squiggle(104,306,232,136,9),'#C7230F','#F0705A',6)): b+=line(z,w+5)+line(z,w,c)+line(z,1.8,h,'transform="translate(-1.5 -2)"')
    # squeeze bottles, seen from the side like the cart's counter
    for x,c in((408,'#FBF3DF'),(458,'#C7301C')):
        d=f'M{x-19} 176C{x-19} 160 {x-9} 156 {x-7} 148L{x-3} 104L{x+3} 104L{x+7} 148C{x+9} 156 {x+19} 160 {x+19} 176L{x+19} 282C{x+19} 292 {x-19} 292 {x-19} 282Z'
        b+=shadow(d,7,8)+inked(d,c)+line(f'M{x-10} 176L{x-10} 268',4,'#fff','opacity=".7"')+line(f'M{x-8} 150L{x+8} 150M{x-19} 178L{x+19} 178',2.6)
    save('halal-cart-chicken-and-rice','Halal cart chicken over yellow rice with lettuce, tomato, white sauce and red sauce','#47707C',b,'<path id="g" d="M-7 0C-5-3.4 5-3.4 7 0C5 3-5 3-7 0Z" fill="#F8D665" stroke="#A8720F" stroke-width="1.5"/>')

def elote():
    R=random.Random(30);cx,cy=190,182
    o,i=bowl(R,cx,cy,158,'#2F6F6A','#C98B1F',22);b=o
    for x,y in scatter(R,175,16.5,disc(cx,cy,127),(60,50,320,314)): b+=f'<use href="#{R.choice("kkkkkc")}" transform="translate({f(x)} {f(y)}) rotate({R.randint(0,359)}) scale({R.uniform(.95,1.15):.2f})"/>'
    for x,y in scatter(R,20,32,disc(cx,cy,116),(70,60,310,300)): b+=dice(R,x,y,11,'#A8456B',2)
    for x,y in scatter(R,24,27,disc(cx,cy,114),(70,60,310,300)):
        d=blob(R,x,y,R.uniform(7,12),R.uniform(6,9),.2,R.uniform(0,90),8);b+=fill(d,'#FFFAEC')+line(d,2.1)
    for x,y in scatter(R,9,48,disc(cx,cy,104),(80,70,300,290)): b+=ring(R,x,y,10,'#6F8F35','#D8E0A0')
    for x,y in scatter(R,14,44,disc(cx,cy,110),(80,70,300,290)): b+=leaf(R,x,y,R.uniform(.95,1.25),R.uniform(0,360))
    for x,y in scatter(R,46,12,disc(cx,cy,120),(66,56,316,306)): b+=f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R.uniform(1.3,2.4))}" fill="#C7301C"/>'
    b+=line(i,3)
    # charred cob
    c='M-27-96C-20-116 20-116 27-96C37-50 36 40 27 88C18 102-18 102-27 88C-36 40-37-50-27-96Z'
    husk='M-24 74C-40 96-34 128-10 140C-4 144 6 144 12 140C36 126 40 96 24 74C10 92-10 92-24 74Z'
    g=shadow(c,7,8)+shadow(husk,7,8)+fill(c,'#EDB52E')
    for r in range(15):
        for q in range(4):
            x=-22+q*14.6+(0 if r%2 else 1.5);y=-94+r*12.6
            if r in(0,14) and q in(0,3): continue
            t=R.random();g+=f'<rect x="{f(x-6.4)}" y="{f(y-5.5)}" width="12.8" height="11" rx="4.5" fill="{"#5A3312" if t<.13 else "#C9821F" if t<.27 else "#F8D04E"}" stroke="#8A5A10" stroke-width="1.6"/>'
    g+=line(c,3.6)+fill(husk,'#9DB45C')+line('M-14 92Q-14 118-2 138M0 94L2 140M14 92Q16 116 6 138',2.2,'#5F7A35')+line(husk,3.6)
    b+=at(g,418,148,14,.98)+limewedge(372,318,-20,.9)
    K='<path id="{}" d="M-8-5C-6-10 7-10 9-4C10 3 4 9 0 9C-5 9-10 2-8-5Z" fill="{}" stroke="#1B1712" stroke-width="1.9"/>'
    save('ensalada-de-elote-mexican-street-corn-salad','Bowl of street corn salad with cotija and cilantro beside a charred cob','#C9543A',b,K.format('k','#F6C93F')+K.format('c','#C9821F'))

ALL=(ramen,naan,birria,maitai,tandoori,pastrami,katsu,pizza,chickensandwich,mussels,banhmi,khaosoi,halal,elote)

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    for fn in ALL: fn()
