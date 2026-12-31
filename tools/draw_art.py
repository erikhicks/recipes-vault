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
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    for fn in(ramen,naan,birria,maitai):fn()
