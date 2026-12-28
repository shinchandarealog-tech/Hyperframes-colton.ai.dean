"""v4 composition: beat transitions, person-in-front text, flash cut-outs, client tag style."""
import os,sys,importlib.util
D=os.path.dirname(os.path.abspath(__file__));P=os.path.dirname(D)
sp=importlib.util.spec_from_file_location("c",D+"/build-cut-v4.py");C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
B,END=C.B,C.ENDB*C.B; q=lambda b:round(round(b*B*30)/30,4)      # beat -> exact frame time
bs=[e[0] for e in C.E]+[C.ENDB]; nxt=lambda b:bs[bs.index(b)+1]
# --- client tag: (start, end, text, size); | = line break
T=[(.1,2.84,"WEDDING & FESTIVAL|SHOPPING?",70),(5.28,7.18,"ARUN VASTRA BHANDAR",66),(9.36,10.54,"इतनी लंबी लाइनें!",80),(11.2,13.4,"घंटों का इंतज़ार",80),
(13.9,16.6,"भीड़ देखिए!",84),(18.55,20.14,"सालों का TRUST",80),(21.2,23.4,"COLLECTION",84),(26.4,28.28,"WEDDING & FESTIVE WEAR",60),
(28.6,29.7,"GENTS WEAR",84),(29.76,30.2,"SHERWANI",84),(30.24,31.16,"INDO-WESTERN",84),(31.2,32.12,"KURTA",84),
(33.8,35.94,"LADIES WEAR",84),(36.0,40.7,"LEHENGA",84),(42.24,44.5,"SAFARI SUIT FABRICS",66),(47.1,50.3,"PREMIUM PACKAGING",70),
(58.62,59.46,"FABRIC QUALITY",80),(63.36,65.7,"इतने अच्छे COLLECTIONS",66),(67.6,69.4,"WEDDING & FESTIVAL|SHOPPING",70),(69.6,71.9,"एक ही जगह पर",80),(73.0,76.28,"ARUN VASTRA BHANDAR",66)]
# --- text behind the person: beat -> (lines, size, top y, end beat)
# "*n" = the word repeated in n stacked rows (first solid, rest outlined)
K={6:("जरूर देखना",212,515,10),49:("FESTIVE|WEAR",212,400,55),93:("VIP BOX",222,300,98),107:("SHERWANI*4",164,230,108),108:("INDO-WESTERN*4",114,250,110),110:("KURTA*3",262,230,114),
114:("SHERWANI*5",164,190,117),117:("INDO-WESTERN*6",114,230,120),120:("KURTA*4",262,190,122),124:("FITTING*3",215,215,126),137:("GENUINE|FABRIC",192,150,139)}
def rows(t):
    if "*" in t: w,n=t.split("*");return [(w,k>0) for k in range(int(n))]
    return [(w,False) for w in t.split("|")]
FG=[6,49,93,107,108,110,112]+list(range(114,122))+[124,137]
TR={6:"L",10:"R",13:"Z",15:"L",19:"R",22:"Z",25:"F",28:"L",33:"P",35:"P",37:"R",42:"F",45:"U",47:"U",49:"Z",55:"L",57:"L",59:"S",62:"F",63:"F",65:"F",67:"Z",72:"L",75:"U",77:"Z",80:"R",82:"Z",
85:"L",88:"Z",93:"F",98:"R",107:"Z",108:"L",110:"R",112:"Z",124:"P",126:"Z",128:"L",130:"R",132:"S",134:"L",136:"P",137:"F",139:"L",142:"Z",143:"L",145:"R",147:"F",148:"F",149:"F",150:"L",152:"Z",159:"F"}
BURN=[("film-burn-02",31,1.18,1.52,1),("red-light-leak",70,.47,1.1,1),("film-burn-01",105,.07,.92,1),("mix-film-burn",122,.3,.95,.9),("film-burn-01",154,.07,.92,1)]
esc=lambda s:s.replace("&","&amp;")
h=[];js=[]
for n,b in enumerate(FG):
    a,e=q(b),q(nxt(b)); drop=114<=b<122
    if drop: h.append(f'<div id="bg{b}" class="clip bgf {"g" if b%2 else ""}" data-start="{a}" data-duration="{round(min(.24,e-a),4)}" data-track-index="2"><i></i><i></i></div>')
texts="".join(f'<div id="k{b}" class="clip kt" data-start="{q(b)}" data-duration="{round(q(e)-q(b),4)}" data-track-index="3" style="top:{y}px;font-size:{s}px"><div id="kk{b}">'+"".join(f'<span{" class=o" if o else ""} data-t="{l}"><b>{l}</b></span>' for l,o in rows(t))+'</div></div>' for b,(t,s,y,e) in K.items())
fg="".join(f'<video id="fg{b}" class="full{" cutout" if 114<=b<122 else ""}" data-start="{q(b)}" data-duration="{round(q(nxt(b))-q(b),4)}" data-track-index="4" src="assets/fg/fg-{b}.webm" muted playsinline></video>' for b in FG)
burn="".join(f'<video id="fx{i}" class="full scr" style="opacity:{o}" data-start="{round(q(b)-pk,3)}" data-duration="{d}" data-track-index="{5+i%2}" src="assets/{f}.mp4" muted playsinline></video>' for i,(f,b,pk,d,o) in enumerate(BURN))
tags="".join(f'<div id="t{i}" class="clip tag" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="{7+i%2}"><div class="plate" id="p{i}" style="font-size:{s}px">{"".join(f"<span>{esc(l)}</span>" for l in t.split("|"))}</div></div>' for i,(a,b,t,s) in enumerate(T))
for i,(a,b,t,s) in enumerate(T):
    js.append(f'tag({i},{a},{b});')
for b in K: js.append(f'ktext({b},{q(b)},{q(K[b][3])});')
for b,t in TR.items():
    js.append(f'tr("{t}",{q(b)},{.5 if b in (62,63,65,147,148,149) else .85});')
for b in range(114,122): js.append(f'pop({q(b)},{b%2});')
for b in range(0,159,2):      # pulse on every downbeat that is not already a cut
    if b not in bs and not any(a<=b<c for a,c in ((17,19),(90,93),(101,103),(156,159))): js.append(f'pulse({q(b)});')
OUT=q(159)
for a,b,o in ((17,19,"60% 70%"),(90,93,"52% 62%"),(101,103,"50% 45%"),(156,159,"48% 42%")): js.append(f'punch({q(a)},{q(b)},"{o}");')
open(P+"/index.html","w").write('''<!doctype html>
<html lang="hi" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
@font-face{font-family:"Tag";font-weight:700;src:url("assets/fonts/noto-serif-devanagari-devanagari-700-normal.woff2") format("woff2");unicode-range:U+0900-097F,U+200C-200D,U+25CC}
@font-face{font-family:"Tag";font-weight:700;src:url("assets/fonts/noto-serif-display-latin-700-normal.woff2") format("woff2");unicode-range:U+0000-00FF,U+2013-2014,U+2018-201D}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#000}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#00160f;font-family:"Tag",serif;font-weight:700}
#A,#Bz{position:absolute;inset:0;will-change:transform}
.full{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}
.scr{mix-blend-mode:screen;pointer-events:none}
.cutout{filter:drop-shadow(5px 0 0 #f3d98b) drop-shadow(-5px 0 0 #f3d98b) drop-shadow(0 -5px 0 #f3d98b)}
.vig{position:absolute;inset:0;background:radial-gradient(120% 90% at 50% 46%,rgba(0,0,0,0) 62%,rgba(0,18,11,.42) 100%)}
.bgf{position:absolute;inset:0;background:radial-gradient(80% 50% at 50% 42%,#0b5a3a 0%,#00341f 45%,#001c12 100%)}
.bgf.g{background:radial-gradient(80% 50% at 50% 42%,#fff3c4 0%,#e9c46a 45%,#a8761f 100%)}
.bgf i{position:absolute;left:50%;top:42%;width:1000px;height:1000px;margin:-500px;border:5px solid #e9c46a;border-radius:50%}
.bgf i+i{width:1080px;height:1080px;margin:-540px;border:7px dotted #e9c46a}.bgf.g i{border-color:#00341f}
.kt{position:absolute;left:0;width:1080px;text-align:center;line-height:.93;letter-spacing:-.01em}
.kt span{position:relative;display:block;white-space:nowrap}
.kt span::before{content:attr(data-t);position:absolute;inset:0;color:#00281b;-webkit-text-stroke:20px #00281b;filter:drop-shadow(0 14px 18px rgba(0,0,0,.45))}
.kt b{position:relative;padding:.06em 0;background:linear-gradient(180deg,#fff6cf 12%,#f3d98b 42%,#c8953a 72%,#f6e0a0 92%);-webkit-background-clip:text;background-clip:text;color:transparent}
.kt .o::before{color:transparent;-webkit-text-stroke:5px #00281b;filter:none;opacity:.8}.kt .o b{background:none;color:rgba(214,170,84,.38)}
.kt span+span{margin-top:-.02em}
.tag{position:absolute;left:65px;width:950px;top:1240px;height:200px;display:flex;align-items:flex-end;justify-content:center}
.plate{padding:.22em .62em .3em;line-height:1.16;text-align:center;white-space:nowrap;background:linear-gradient(180deg,#00301f,#00231a);border-radius:44px 0 44px 0;box-shadow:0 0 0 2px rgba(243,217,139,.5),0 16px 38px rgba(0,0,0,.42)}
.plate span{display:block;letter-spacing:.015em;background:linear-gradient(180deg,#fff4c9 15%,#f0d47f 55%,#d9b257 90%);-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-stroke:.7px #f0d47f}
#flash{position:absolute;inset:0;background:#fff6da;opacity:0}
#out{position:absolute;inset:0;background:radial-gradient(90% 60% at 50% 42%,rgba(0,64,40,.80),rgba(0,22,14,.95));display:flex;flex-direction:column;align-items:center;padding-top:380px}
#logo{width:760px;height:760px;filter:drop-shadow(0 24px 60px rgba(0,0,0,.6))}
#out .plate{font-size:62px;margin-top:64px}
</style></head><body>
<svg width="0" height="0" style="position:absolute"><filter id="bx" x="-10%" y="0" width="120%" height="100%"><feGaussianBlur id="gx" stdDeviation="0 0"/></filter></svg>
<div id="root" data-composition-id="main" data-start="0" data-duration="'''+f"{END:.2f}"+'''" data-width="1080" data-height="1920">
<div id="A"><div id="Bz">
<video id="cut" class="full" data-start="0" data-duration="'''+f"{END:.2f}"+'''" data-track-index="0" src="assets/cut.mp4" muted playsinline></video>
'''+"\n".join(h)+texts+fg+'''
</div></div>
<div class="vig"></div>
'''+burn+tags+f'''
<div id="out" class="clip" data-start="{OUT}" data-duration="{round(END-OUT,4)}" data-track-index="9"><img id="logo" src="assets/logo.png" alt="Arun Vastra Bhandar" /><div class="plate" id="op"><span>CHANDNI CHOWK, DELHI</span></div></div>
<div id="flash"></div>
<audio id="mix" data-start="0" data-duration="{END:.2f}" data-track-index="10" src="assets/mix.wav" data-volume="1"></audio>
</div>
<script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}}),E=.004,NR={{immediateRender:false}};'''+'''
const ft=(s,a,b,t)=>tl.fromTo(s,a,{...b,...NR},t);
function blur(t,x,y,pre,post){tl.set("#A",{filter:"url(#bx)"},t-pre-E);
  if(pre)ft("#gx",{attr:{stdDeviation:"0 0"}},{attr:{stdDeviation:x+" "+y},duration:pre-E,ease:"power2.in"},t-pre);
  ft("#gx",{attr:{stdDeviation:x+" "+y}},{attr:{stdDeviation:"0 0"},duration:post,ease:"power3.out"},t-E);tl.set("#A",{filter:"none"},t+post);}
function flash(t,o,d){ft("#flash",{opacity:o},{opacity:0,duration:d,ease:"power2.out"},t-E);}
function move(t,a,b){const Z={x:0,y:0,scale:1,rotation:0};ft("#A",Z,{...Z,...a,duration:.1-E,ease:"power3.in"},t-.1);ft("#A",{...Z,...b},{...Z,duration:.3,ease:"expo.out"},t-E);}
function tr(k,t,o){
  if(k=="L"){move(t,{x:-185,scale:1.36},{x:185,scale:1.36});blur(t,70,0,.1,.2);}
  if(k=="R"){move(t,{x:185,scale:1.36},{x:-185,scale:1.36});blur(t,70,0,.1,.2);}
  if(k=="U"){move(t,{y:-300,scale:1.36},{y:300,scale:1.36});blur(t,0,80,.1,.2);}
  if(k=="Z"){move(t,{scale:1.45},{scale:1.32});blur(t,16,16,.1,.16);}
  if(k=="S"){move(t,{rotation:-9,scale:1.55},{rotation:9,scale:1.55});blur(t,34,34,.1,.2);}
  if(k=="P"){ft("#A",{scale:1.14},{scale:1,duration:.3,ease:"expo.out"},t-E);}
  if(k=="F"){ft("#A",{scale:1.12},{scale:1,duration:.3,ease:"expo.out"},t-E);flash(t,o,.2);}
}
function pulse(t){ft("#Bz",{scale:1.05},{scale:1,duration:.36,ease:"power2.out"},t-E);}
function punch(a,b,o){tl.set("#Bz",{transformOrigin:o},a-E);ft("#Bz",{scale:1.3},{scale:1.2,duration:.3,ease:"expo.out"},a-E);tl.set("#Bz",{scale:1,transformOrigin:"50% 50%"},b-E);}
function pop(t,g){ft("#A",{scale:1.2},{scale:1,duration:.34,ease:"expo.out"},t-E);flash(t,g?.45:.7,.12);}
function ktext(b,t,e){ft("#kk"+b,{opacity:0,scale:.72,y:90},{opacity:1,scale:1,y:0,duration:Math.min(.32,(e-t)*.5),ease:"back.out(1.5)"},t);tl.to("#kk"+b,{scale:1.05,duration:Math.max(.05,e-t-.33),ease:"none"},t+.33);}
function tag(i,a,b){const s=b-a<1.2;ft("#p"+i,{opacity:1,clipPath:"inset(-40px 100% -40px -40px)",x:-24},{clipPath:"inset(-40px -40px -40px -40px)",x:0,duration:s?.16:.28,ease:"power3.out"},a);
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
