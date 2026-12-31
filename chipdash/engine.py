"""The whole game, written as a tiny CHIP-8 assembler in Python."""
from .cube import FRAMES
from .font import FONT, CHARS


def encode(level):
    """Turns map columns into a table of distinct column kinds plus one index per column."""
    N,S,P,coins,_=level
    kinds=[(0,0,0)]; tiles=[]
    for t in range(N+18):
        s=(S[t]&0x7FFF) if t<len(S) else 0
        p=(P[t]&~s&0x7FFF) if t<len(P) else 0
        dn=sum(1<<r for r in range(1,15) if p>>r&1 and s>>(r+1)&1); up=p&~dn
        for c,h in coins:
            if c==t: s&=~(1<<h); up|=1<<h; dn|=1<<h
        k=(s,up,dn)
        if k not in kinds: kinds.append(k)
        tiles.append(kinds.index(k))
    return kinds,tiles


def build(level,sc,arc):
    """Returns (rom, labels, level_pointer). sc: 1 = CHIP-8, 2 = SUPER-CHIP."""
    N,S,P,coins,ports=level
    T=N; P0=3
    kinds,tiles=encode(level)
    def glyph(c):
        rows=[int(FONT[c][i*3:i*3+3],2)<<5 for i in range(5)]
        if sc==2: rows=[sum(3<<(6-2*i) for i in range(4) if r&(0x80>>i)) for r in rows for _ in (0,1)]
        return rows
    code=[];lab={}
    def L(n): assert n not in lab,n; lab[n]=0x200+len(code)*2
    def I(*o): code.extend(o)
    J=lambda n:I((0x1000,n,0)); CALL=lambda n:I((0x2000,n,0)); A=lambda n,o=0:I((0xA000,n,o))
    ld=lambda x,n:0x6000|x<<8|(n&255); add=lambda x,n:0x7000|x<<8|(n&255)
    op=lambda x,y,k:0x8000|x<<8|y<<4|k
    mov,OR,AND,XOR,ADD,SUB=[(lambda k:lambda x,y:op(x,y,k))(k) for k in range(6)]
    SHR=lambda x:op(x,x,6); se=lambda x,n:0x3000|x<<8|(n&255); sne=lambda x,n:0x4000|x<<8|(n&255)
    drw=lambda x,y:0xD000|x<<8|y<<4|4*sc; RET=0x00EE; SKP,SKNP=0xEE9E,0xEEA1
    addI=lambda x:0xF01E|x<<8; load=lambda x:0xF065|x<<8; store=lambda x:0xF055|x<<8
    CLR=0x00E0
    def put(name,x,y): I(ld(9,x*sc),ld(7,y*sc)); A(name); I(drw(9,7))
    strs=bytearray()
    def say(t,x,y):
        I(ld(2,len(strs)),ld(9,x*sc),ld(7,y*sc)); CALL('text')
        strs.extend([CHARS.index(c) for c in t]+[255])
    def seconds(ticks,n):
        I(ld(0,ticks),0xF015); L(n); I(0xF007,se(0,0)); J(n)
    def waitkey(n):
        I(ld(0xE,5)); L(n+'a'); I(SKP); J(n+'a'); L(n+'b'); I(SKNP); J(n+'b')
    I(0x00FF if sc==2 else CLR, CLR)
    for t,y in (('CHIP DASH',2),('CHIP-8 PORT',8),('BY ANTON, CLAUDE',14),('ORIGINAL BY',20),('SOTIES24, CLAUDE',26)):
        say(t,32-2*len(t),y)
    seconds(210,'t1'); seconds(210,'t2')
    L('title'); I(0x00FF if sc==2 else CLR, CLR)
    say('CHIP DASH',14,1)
    for i,n in enumerate(('pl0','pl1')): put(n,28,11+4*i); put(n+'r',32,11+4*i)
    for x in range(0,64,4): put('floor',x,27)
    I(ld(6,0),ld(0xB,23)); put_hop=lambda:(I(mov(9,6),mov(7,0xB)),A('cube'),I(drw(9,7)))
    CALL('hop')
    L('ml'); I(ld(0,4),0xF015); CALL('hop')
    I(add(6,2*sc),ld(0,64*sc-1),AND(6,0),ld(0xB,23*sc),mov(0,6),ld(1,16*sc),AND(0,1),se(0,0),ld(0xB,19*sc)); CALL('hop')
    I(ld(0xE,5),SKNP); J('go')
    L('mw'); I(0xF007,se(0,0)); J('mw'); J('ml')
    L('hop'); I(mov(9,6),mov(7,0xB)); A('cube'); I(drw(9,7),RET)
    L('go'); I(SKNP); J('go'); I(CLR)
    say('STEREO',20,2); say('MADNESS',18,11)
    for i in range(3): put('coin',20+10*i,20)
    put('cube',30,26); waitkey('k')
    def var(n): A(n); I(load(0))
    def setv(n): A(n); I(store(0))
    def poll(): I(ld(0xE,5),SKNP); CALL('latch')
    def at(t,skip):
        I((0x3000,'PH',t)); J(skip); I((0x3100,'PL',t)); J(skip)
    R=4*sc
    L('start'); A('pinit'); I(load(1)); A('ptr'); I(store(1),ld(0xB,0),ld(0xC,0),ld(0xD,0),ld(8,0),ld(0,0)); setv('key'); setv('rot'); setv('oldh'); CALL('redraw')
    L('loop')
    I(mov(0,0xB)); setv('oldh')
    A('ptr'); I(load(1))
    for n,c in enumerate(ports):
        at(c-P0-1,f'p{n}'); I(ld(0xE,1),XOR(0xD,0xE),ld(0xC,0)); L(f'p{n}')
    CALL('getp'); I(ld(6,P0+1),addI(6),load(0),mov(0xE,0)); CALL('kind')
    I(mov(6,0),mov(7,1),mov(9,2),mov(0xA,3),XOR(9,4),XOR(0xA,5),AND(4,2),AND(5,3))
    I(se(0xD,0)); J('ship')
    I(se(0xC,0)); J('air')
    var('key'); I(ld(0xE,5),SKNP,ld(0,1),se(0,0),ld(0xC,1),se(0xC,0)); J('air')
    CALL('below'); I(se(0xE,0)); J('col'); I(ld(0xC,6))
    L('air'); A('jmp'); I(addI(0xC),load(0),se(0xC,15),add(0xC,1),sne(0,1)); J('up'); I(sne(0,0)); J('col')
    CALL('below'); I(se(0xE,0)); J('land'); I(add(0xB,255)); CALL('below'); I(se(0xE,0))
    L('land'); I(ld(0xC,0)); J('col')
    L('up'); I(se(0xB,13),add(0xB,1)); CALL('solid'); I(se(0xE,0),add(0xB,255)); J('col')
    L('ship'); I(ld(0xE,5),SKP); J('sink')
    I(se(0xB,13),add(0xB,1)); CALL('solid'); I(se(0xE,0),add(0xB,255)); J('col')
    L('sink'); CALL('below'); I(sne(0xE,0),add(0xB,255))
    L('col'); I(ld(0,0)); setv('key')
    CALL('solid'); I(se(0xE,0)); J('die')
    CALL('bit'); I(AND(0,9),AND(1,0xA),OR(0,1),se(0,0)); J('die')
    CALL('bit'); I(AND(0,4),AND(1,5),OR(0,1),ld(1,4),se(0,0),0xF118)
    # camera moves only between columns, then everything is redrawn once
    I(mov(0xE,0xB),SUB(0xE,8),se(0xF,0)); J('c1'); I(add(8,-4)); CALL('redraw'); J('c2')
    L('c1'); I(ld(0,5),SUB(0,0xE),se(0xF,0)); J('c2'); I(add(8,4)); CALL('redraw')
    L('c2')
    for half in (1,2):
        I(ld(0,3),0xF015)
        # V2 = new cube y (half way up or down on the first half), V3 = sprite offset
        var('oldh') if half==1 else I(mov(0,0xB))
        I(mov(0xE,0xB),ADD(0xE,0),SUB(0xE,8),SUB(0xE,8),ADD(0xE,0xE)); I(*([ADD(0xE,0xE)] if sc==2 else []))
        I(ld(2,27*sc),SUB(2,0xE))
        var('rot'); I(add(0,1),sne(0xC,0),ld(0,0)); setv('rot')
        I(ld(1,7 if sc==2 else 3),AND(0,1),ADD(0,0),ADD(0,0)); I(*([ADD(0,0)] if sc==2 else []))
        I(se(0xD,0),ld(0,64 if sc==2 else 16),mov(3,0))
        if sc==1:
            CALL('cube_'); CALL(f'scroll{half}')
        else:
            A('cy'); I(load(1),ld(9,P0*R),mov(7,0)); A('rot_g'); I(addI(1),drw(9,7),0x00FC)   # erase, scroll,
            CALL('fresh')                                                                     # redraw at once
            I(ld(9,124),ld(0xA,8*half),ld(6,16),se(8,0)); J(f'ng{half}'); I(ld(7,62)); A('fl1'); I(0xD971); L(f'ng{half}')
            CALL('getp'); I(addI(6),load(0),mov(0xE,0),se(0xE,0)); CALL('draw')
        if half==2:
            A('ptr'); I(load(1),add(1,1),sne(1,0),add(0,1)); A('ptr'); I(store(1))
        L(f'wt{half}'); poll(); I(0xF007,se(0,0)); J(f'wt{half}')
    A('ptr'); I(load(1)); at(T-11,'loop_'); J('end')
    L('loop_'); J('loop')
    L('die'); I(ld(0,8),0xF018,ld(0,30),0xF015)
    L('dw'); I(0xF007,se(0,0)); J('dw'); J('start')
    L('end'); I(CLR)
    say('LEVEL COMPLETE',4,4); say('6 - RESTART',10,16); say('5 - MENU',16,24)
    I(ld(0xE,5)); L('e1'); I(SKNP); J('e1')
    I(ld(0xE,6)); L('e2'); I(SKNP); J('e2')
    L('e3'); I(ld(0xE,6),SKP); J('e4'); J('start')
    L('e4'); I(ld(0xE,5),SKP); J('e3')
    L('e5'); I(SKNP); J('e5'); J('title')
    L('text'); A('str'); I(addI(2),load(0),sne(0,255),RET); A('font'); I(*[addI(0)]*(5*sc)); I(0xD970|((5*sc)&15),add(9,4*sc),add(2,1)); J('text')
    L('latch'); I(ld(0,1)); setv('key'); I(RET)
    if sc==1:
        # replace the drawn cube in one go, and only if it changed
        L('cube_'); A('cy'); I(load(1),se(0,2)); J('cc'); I(sne(1,3),RET)
        L('cc'); I(ld(9,P0*R),mov(7,0)); A('rot_g'); I(addI(1),drw(9,7))
    L('fresh'); I(ld(9,P0*R),mov(7,2)); A('rot_g'); I(addI(3),drw(9,7),mov(0,2),mov(1,3)); A('cy'); I(store(1),RET)
    if sc==1:
        for half in (1,2):
            L(f'scroll{half}'); I(ld(6,0))
            L(f's{half}'); CALL('getp'); I(addI(6),load(0),mov(0xE,0),sne(0xE,0)); J(f'n{half}')
            I(mov(9,6),ADD(9,9),ADD(9,9),add(9,-2*half),ld(0xA,4))                        # middle
            I(se(6,0)); J(f'a{half}'); I(ld(9,0),ld(0xA,8 if half==1 else 12))           # left edge
            L(f'a{half}'); I(se(6,16)); J(f'b{half}'); I(ld(9,62 if half==1 else 60),ld(0xA,16 if half==1 else 20))
            L(f'b{half}'); CALL('draw')
            L(f'n{half}'); poll(); I(add(6,1),se(6,17)); J(f's{half}'); I(RET)
    L('redraw'); I(CLR,ld(9,0),ld(7,31*sc)); A('line')
    L('gl'); I(sne(8,0),0xD971,add(9,8),se(9,64*sc)); J('gl')
    I(ld(6,0))
    L('rd'); CALL('getp'); I(addI(6),load(0),mov(0xE,0),mov(9,6),ADD(9,9),ADD(9,9)); I(*([ADD(9,9)] if sc==2 else [])); I(ld(0xA,0),se(0xE,0)); CALL('draw'); I(add(6,1),se(6,16)); J('rd')
    # the cube as it stands now, on the freshly cleared screen
    I(mov(0xE,0xB),SUB(0xE,8),ADD(0xE,0xE),ADD(0xE,0xE)); I(*([ADD(0xE,0xE)] if sc==2 else []))
    I(ld(2,27*sc),SUB(2,0xE),ld(3,0),se(0xD,0),ld(3,64 if sc==2 else 16)); CALL('fresh'); I(RET)
    L('getp'); L('ptr'); I(0xA000,RET)
    L('kind'); A('kinds'); I(*[addI(0xE)]*6,load(5),RET)
    L('draw'); CALL('kind'); I(sne(8,0)); J('ns'); I(mov(0xE,8))
    L('sh'); I(mov(7,0))
    for lo in (0,2,4): I(SHR(lo),SHR(lo+1),se(0xF,0),add(lo,128))
    I(add(0xE,-1),se(0xE,0)); J('sh')
    L('ns'); I(mov(1,2),AND(1,4),mov(3,7))
    for lo,g in ((0,'blk'),(2,'gup'),(4,'gdn')):
        A(g); I(addI(0xA),ld(7,27*sc),ld(0xE,0x7F),AND(lo,0xE)); CALL(f'm{lo}')
    A('gco'); I(addI(0xA),ld(7,27*sc),ld(0xE,0x7F),AND(1,0xE)); CALL('m1')
    # camera raised: show the top line of the blocks one row below, in the last screen line
    I(sne(8,0),RET,ld(0,1),AND(3,0),sne(3,0),RET); A('blk'); I(addI(0xA),ld(7,31*sc),0xD970|sc,RET)
    for lo in (0,1,2,4):
        L(f'm{lo}'); I(sne(lo,0),RET,SHR(lo),se(0xF,0),drw(9,7),add(7,-4*sc)); J(f'm{lo}')
    L('bit'); A('one'); I(addI(0xB),addI(0xB),load(1),RET)
    L('solid'); CALL('bit'); I(AND(0,6),AND(1,7),OR(0,1),mov(0xE,0),RET)
    L('below'); I(ld(0xE,1),sne(0xB,0),RET,add(0xB,255)); CALL('solid'); I(add(0xB,1),RET)
    data=bytearray()
    def D(n,rows,w=True):
        assert n not in lab,n; lab[n]=0x200+len(code)*2+len(data)
        if w and sc==2:
            rows=[sum(3<<(6-2*i) for i in range(4) if r&(0x80>>i)) for r in rows for _ in (0,1)]
        data.extend(rows)
    G={'blk':[0xF0,0x90,0x90,0xF0],'gup':[0x40,0x40,0xE0,0xE0],'gdn':[0xE0,0xE0,0x40,0x40]}
    if sc==2:
        G={'blk':[0xFF,0xFF,0xC3,0xC3,0xC3,0xC3,0xFF,0xFF],'gup':[0x10,0x10,0x38,0x38,0x7C,0x7C,0xFE,0xFE],'gdn':[0xFE,0xFE,0x7C,0x7C,0x38,0x38,0x10,0x10]}
    coin=[0x60,0xD0,0xD0,0x60] if sc==1 else [0x3C,0x7E,0xE7,0xEF,0xEF,0xE7,0x7E,0x3C]
    G['gco']=[c^u^d for c,u,d in zip(coin,G['gup'],G['gdn'])]
    for n,g in G.items():
        if sc==1:      # whole, middle, left edge 1 and 2, right edge 1 and 2
            D(n,[v&255 for f in (lambda v:v, lambda v:v^(v>>2), lambda v:v^(v<<2), lambda v:v<<2, lambda v:v&0xC0, lambda v:v^((v&0xC0)>>2)) for v in map(f,g)],False)
        else:          # whole, left half, right half
            D(n,g+[v&0xF0 for v in g]+[(v<<4)&255 for v in g],False)
    D('coin',coin,False)
    if sc==1:
        fr=[0xF0,0x90,0x90,0xF0, 0x70,0x90,0x90,0xE0, 0x60,0x90,0x90,0x60, 0xE0,0x90,0x90,0x70]
        D('cube',fr[:4]); D('rot_g',fr+[0x80,0xE0,0xF0,0x60])
    else:
        rot=list(FRAMES); D('cube',rot[:8],False); D('rot_g',rot+[0x60,0x78,0x6E,0xFF,0xFF,0x7E,0,0],False)
    for v in ('key','rot','oldh'): D(v,[0],False)
    D('cy',[0,0],False); D('fl1',[0xF0],False)
    D('floor',[0xF0,0,0,0])
    D('pl0',[0x80,0xE0,0xF0,0xF0]); D('pl0r',[0,0,0,0xC0]); D('pl1',[0xF0,0xF0,0xE0,0x80]); D('pl1r',[0xC0,0,0,0])
    D('font',[b for c in CHARS for b in glyph(c)],False); D('str',strs,False)
    D('line',[0xFF],False)
    D('one',[v for h in range(16) for v in ((1<<h)&255,(1<<h)>>8&255)],False)
    D('jmp',arc,False); D('pinit',[0,0],False)
    D('kinds',[x for k in kinds for v in k for x in (v&255,v>>8)],False); D('level',tiles,False)
    pstart=0xA000|lab['level']; o=lab['pinit']-0x200-len(code)*2; data[o:o+2]=pstart.to_bytes(2,'big')
    rom=bytearray()
    for c in code:
        if isinstance(c,tuple):
            b,n,w=c
            c=b|((pstart+w)>>8) if n=='PH' else b|((pstart+w)&255) if n=='PL' else b|(lab[n]+w)
        rom+=c.to_bytes(2,'big')
    return rom+data,lab,pstart
