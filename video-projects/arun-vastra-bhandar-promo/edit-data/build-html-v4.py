"""v4 composition: beat transitions, person-in-front text, flash cut-outs, client tag style."""
import os,sys,importlib.util
D=os.path.dirname(os.path.abspath(__file__));P=os.path.dirname(D)
sp=importlib.util.spec_from_file_location("c",D+"/build-cut-v4.py");C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
B,END=C.B,C.ENDB*C.B; q=lambda b:int(round(b*B*30)/30*1e4)/1e4      # beat -> frame time, rounded DOWN so a cut-out never starts a frame late
bs=[e[0] for e in C.E]+[C.ENDB]; nxt=lambda b:bs[bs.index(b)+1]
# --- client tag: (start, end, text, size); | = line break
T=[(.1,2.84,"WEDDING & FESTIVAL|SHOPPING?",76),(5.28,7.18,"ARUN VASTRA|BHANDAR",92),(9.36,10.54,"इतनी लंबी लाइनें!",108),(11.2,13.4,"घंटों का इंतज़ार",108),
(14.9,16.6,"भीड़ देखिए!",112),(21.2,23.4,"COLLECTION",112),(26.4,28.28,"WEDDING &|FESTIVE WEAR",92),
(29.76,30.2,"SHERWANI",112),(30.24,31.16,"INDO-WESTERN",104),(31.2,32.12,"KURTA",116),
(33.8,35.94,"LADIES WEAR",108),(36.0,36.93,"LEHENGA",116),(38.4,40.7,"LEHENGA",116),(42.24,44.5,"SAFARI SUIT|FABRICS",94),
(58.62,59.46,"FABRIC QUALITY",96),(63.36,65.7,"इतने अच्छे|COLLECTIONS",96),(67.6,69.4,"WEDDING & FESTIVAL|SHOPPING",76),(69.6,71.9,"एक ही जगह पर",110),(73.0,76.28,"ARUN VASTRA|BHANDAR",92)]
# --- text behind the person: beat -> (lines, size, top y, end beat)
# "*n" = the word repeated in n stacked rows (first solid, rest outlined)
K={6:("जरूर देखना",172,592,10),29:("भीड़|देखिए!",240,170,31),39:("सालों का|TRUST",226,190,42),59.5:("GENTS|WEAR",240,230,62),77:("LEHENGA*2",182,200,80),98:("PREMIUM|PACKAGING",152,170,105),49:("FESTIVE|WEAR",212,400,55),93:("VIP BOX",222,300,98),107:("SHERWANI*3",164,230,108),108:("INDO|WESTERN",176,240,110),110:("KURTA*3",262,230,114),
114:("SHERWANI",168,186,117),117:("INDO-WESTERN",116,226,120),120:("KURTA",220,146,122),124:("FITTING*3",215,215,130),137:("GENUINE|FABRIC",192,150,139)}
def rows(t):
    """lines of (text, outlined repeat row?)"""
    if "*" in t: w,n=t.split("*");return [(w,k>0) for k in range(int(n))]
    return [(l,False) for l in t.split("|")]
FG=[6,28,37,49,59,77,93,98,107,108,110,112,124,137]
# client photos on the chorus: beat -> photo id; a new print lands on the pile with every camera click
PH=[(114,"3842"),(115,"0360"),(116,"3835"),(117,"3885"),(118,"3866"),(119,"3884"),(120,"3906"),(120.5,"3914"),(121,"3899")]
grp=lambda b:next(e for e in (117,120,122) if b<e)
TR={93:"F",107:"F",108:"F",110:"F",159:"F"}   # camera-move transitions are baked in by fx.py
BURN=[("film-burn-02",31,1.18,1.52,1),("red-light-leak",70,.47,1.1,1),("film-burn-01",105,.07,.92,1),("mix-film-burn",122,.3,.95,.9),("film-burn-01",154,.07,.92,1)]
I=lambda b:str(b).replace(".","h")
esc=lambda s:s.replace("&","&amp;")
h=[];js=[]
texts="".join(f'<div id="k{I(b)}" class="clip kt" data-start="{q(b)}" data-duration="{round(q(e)-q(b),4)}" data-track-index="3" style="top:{y}px;font-size:{s}px"><div id="kk{I(b)}">'+"".join(f'<span{" class=o" if o else ""} data-t="{l}"><b>{l}</b></span>' for l,o in rows(t))+'</div></div>' for b,(t,s,y,e) in K.items())
fg="".join(f'<video id="fg{str(b).replace(".","h")}" class="full" data-start="{q(b)}" data-duration="{round(q(nxt(b))-q(b),4)}" data-track-index="4" src="assets/fgx/fg-{b}.webm" muted playsinline></video>' for b in FG)
burn="".join(f'<video id="fx{i}" class="full scr" style="opacity:{o}" data-start="{round(q(b)-pk,3)}" data-duration="{d}" data-track-index="{5+i%2}" src="assets/{f}.mp4" muted playsinline></video>' for i,(f,b,pk,d,o) in enumerate(BURN))
tags="".join(f'<div id="t{i}" class="clip tag" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="{7+i%2}"><div class="plate" id="p{i}" style="font-size:{s}px">{"".join(f"<span>{esc(l)}</span>" for l in t.split("|"))}</div></div>' for i,(a,b,t,s) in enumerate(T))
for i,(a,b,t,s) in enumerate(T):
    js.append(f'tag({i},{a},{b});')
for b in K: js.append(f'ktext("{I(b)}",{q(b)},{q(K[b][3])});')
for b,t in TR.items(): js.append(f'tr("{t}",{q(b)},.7);')
for i,(b,p) in enumerate(PH):
    js.append(f'flash({q(b)},{.95 if b in (114,117,120) else .75},.2);photo({i},{q(b)},{round(q(grp(b))-q(b),4)},{(-3,2.5,-1.5)[i%3]});')
pn=[b for b,_ in PH]+[122]
shot='<div id="pbg">'+"".join(f'<img id="pb{i}" class="clip full" data-start="{q(b)}" data-duration="{round(q(pn[i+1])-q(b),4)}" data-track-index="11" src="assets/photos/b{p}.jpg" alt="" />' for i,(b,p) in enumerate(PH))+'</div>'
prints="".join(f'<div id="ph{i}" class="clip ph" data-start="{q(b)}" data-duration="{round(q(grp(b))-q(b),4)}" data-track-index="{12+i%3}"><div class="pr" id="pr{i}"><img class="pic" src="assets/photos/p{p}.jpg" alt="" /><img id="pc{i}" class="cut" src="assets/photos/c{p}.png" alt="" /></div></div>' for i,(b,p) in enumerate(PH))
for i in range(len(PH)-1):
    if PH[i+1][0]!=grp(PH[i][0]): js.append(f'tl.set("#pc{i}",{{opacity:0}},{q(PH[i+1][0])}-E);')
view=f'<div id="vf" class="clip" data-start="{q(114)}" data-duration="{round(q(122)-q(114),4)}" data-track-index="15"><i></i><i></i><i></i><i></i></div>'
# slow zoom on every shot, in / out in turn (footage + cut-out together, text stays still)
for n,b in enumerate(bs[:-1]):
    a,e=q(b),q(nxt(b)); z=round(1+min(.12,max(.05,.055*(e-a))),3) if e-a>.3 else 1.03
    f,t=(1,z) if n%2==0 and b!=124 else (z,1)   # 124: he walks up to the camera, so ease out
    js.append(f'zoom({a},{round(e-a,4)},{f},{t});')
OUT=q(159)
open(P+"/index.html","w").write('''<!doctype html>
<html lang="hi" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
@font-face{font-family:"Tag";font-weight:700;src:url("assets/fonts/noto-serif-devanagari-devanagari-700-normal.woff2") format("woff2");unicode-range:U+0900-097F,U+200C-200D,U+25CC}
@font-face{font-family:"Tag";font-weight:700;src:url("assets/fonts/noto-serif-display-latin-700-normal.woff2") format("woff2");unicode-range:U+0000-00FF,U+2013-2014,U+2018-201D}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#000}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#00160f;font-family:"Tag",serif;font-weight:700}
#A,.zm{position:absolute;inset:0;will-change:transform}.zm{transform-origin:50% 42%}
.full{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}
.scr{mix-blend-mode:screen;pointer-events:none}
.vig{position:absolute;inset:0;background:radial-gradient(120% 90% at 50% 46%,rgba(0,0,0,0) 62%,rgba(0,18,11,.42) 100%)}
.kt{position:absolute;left:0;width:1080px;text-align:center;line-height:.93;letter-spacing:-.01em}
.kt>div,.tag .plate{opacity:0}
.kt span{position:relative;display:block;white-space:nowrap}
.kt span::before{content:attr(data-t);position:absolute;inset:0;color:#00281b;-webkit-text-stroke:20px #00281b;filter:drop-shadow(0 14px 18px rgba(0,0,0,.45))}
.kt b{position:relative;padding:.06em 0;background:linear-gradient(180deg,#fff6cf 12%,#f3d98b 42%,#c8953a 72%,#f6e0a0 92%);-webkit-background-clip:text;background-clip:text;color:transparent}
.kt .o::before{color:transparent;-webkit-text-stroke:5px #00281b;filter:none;opacity:.8}.kt .o b{background:none;color:rgba(214,170,84,.38)}
.kt span+span{margin-top:-.02em}
.tag{position:absolute;left:65px;width:950px;top:1240px;height:200px;display:flex;align-items:flex-end;justify-content:center}
.plate{padding:.22em .62em .3em;line-height:1.16;text-align:center;white-space:nowrap;background:linear-gradient(180deg,#00301f,#00231a);border-radius:44px 0 44px 0;box-shadow:0 0 0 2px rgba(243,217,139,.5),0 16px 38px rgba(0,0,0,.42)}
.plate span{display:block;letter-spacing:.015em;background:linear-gradient(180deg,#fff4c9 15%,#f0d47f 55%,#d9b257 90%);-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-stroke:.7px #f0d47f}
#pbg img{filter:brightness(.72)}
.ph{position:absolute;left:70px;top:150px;width:940px;height:1500px}.pr{position:absolute;inset:0;transform-origin:50% 60%;opacity:0}
.pr .pic{position:absolute;left:40px;top:300px;width:860px;height:1180px;outline:22px solid #fffaf0;box-shadow:0 0 0 25px #c8953a,0 40px 80px 20px rgba(0,0,0,.5)}
.pr .cut{position:absolute;left:0;top:0;width:940px;height:1500px;filter:drop-shadow(0 6px 14px rgba(0,0,0,.35))}
#vf i{position:absolute;width:90px;height:90px;border:6px solid #fff;filter:drop-shadow(0 2px 6px rgba(0,0,0,.5))}
#vf i:nth-child(1){left:44px;top:70px;border-right:0;border-bottom:0}#vf i:nth-child(2){right:44px;top:70px;border-left:0;border-bottom:0}
#vf i:nth-child(3){left:44px;top:1690px;border-right:0;border-top:0}#vf i:nth-child(4){right:44px;top:1690px;border-left:0;border-top:0}
#flash{position:absolute;inset:0;background:#fff6da;opacity:0}
#out{position:absolute;inset:0;background:radial-gradient(90% 60% at 50% 42%,rgba(0,64,40,.80),rgba(0,22,14,.95));display:flex;flex-direction:column;align-items:center;padding-top:380px}
#logo{width:760px;height:760px;filter:drop-shadow(0 24px 60px rgba(0,0,0,.6))}
#out .plate{font-size:62px;margin-top:64px}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="'''+f"{END:.2f}"+'''" data-width="1080" data-height="1920">
<div id="A"><div class="zm"><video id="cut" class="full" data-start="0" data-duration="'''+f"{END:.2f}"+'''" data-track-index="0" src="assets/cut-fx.mp4" muted playsinline></video></div>
'''+shot+texts+prints+'<div class="zm">'+fg+'''</div></div>
<div class="vig"></div>
'''+view+burn+tags+f'''
<div id="out" class="clip" data-start="{OUT}" data-duration="{round(END-OUT,4)}" data-track-index="9"><img id="logo" src="assets/logo.png" alt="Arun Vastra Bhandar" /><div class="plate" id="op"><span>CHANDNI CHOWK, DELHI</span></div></div>
<div id="flash"></div>
<audio id="mix" data-start="0" data-duration="{END:.2f}" data-track-index="10" src="assets/mix.wav" data-volume="1"></audio>
</div>
<script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}}),E=.004,NR={{immediateRender:false,lazy:false}};'''+'''
const ft=(s,a,b,t)=>tl.fromTo(s,a,{...b,...NR},Math.max(0,t));   // never negative: GSAP would shift the whole timeline
function flash(t,o,d){ft("#flash",{opacity:o},{opacity:0,duration:d,ease:"power2.out"},t-E);}
function tr(k,t,o){flash(t,o,.22);}
function zoom(t,d,a,b){ft(".zm",{scale:a},{scale:b,duration:d,ease:"none"},t-E);}
function ktext(b,t,e){ft("#kk"+b,{opacity:0,y:60,scale:.82},{opacity:1,y:0,scale:1,duration:Math.min(.36,(e-t)*.5),ease:"back.out(1.6)"},t-E);}
function photo(i,t,d,r){ft("#pr"+i,{opacity:1,scale:1.16,rotation:r*2.2,y:40},{opacity:1,scale:1,rotation:r,y:0,duration:.2,ease:"power3.out"},t-E);tl.to("#pr"+i,{scale:1.035,duration:d-.2,ease:"none"},t+.2);}
function tag(i,a,b){const s=b-a<1.2;ft("#p"+i,{opacity:1,scale:.6,y:36},{opacity:1,scale:1,y:0,duration:s?.2:.34,ease:"back.out(1.9)"},a);
  if(b-a>1.2)tl.to("#p"+i,{opacity:0,y:18,duration:.12,ease:"power2.in"},b-.13);}
'''+"\n".join(js)+f'''
ft("#logo",{{scale:.55,opacity:0,rotation:-8}},{{scale:1,opacity:1,rotation:0,duration:.48,ease:"back.out(1.7)"}},{OUT});
tl.to("#logo",{{scale:1.04,duration:1.8,ease:"none"}},{OUT+.5});
tl.set("#op",{{opacity:0}},{OUT-.2:.3f});
ft("#op",{{clipPath:"inset(-40px 100% -40px -40px)",opacity:1}},{{clipPath:"inset(-40px -40px -40px -40px)",duration:.34,ease:"power3.out"}},{q(160)});
tl.set({{}},{{}},{END:.2f});
window.__timelines["main"]=tl;
</script></body></html>
''')
print("ok",len(T),len(FG))
