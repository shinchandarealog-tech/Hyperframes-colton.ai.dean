import os
# start, end, kicker, main, main font-size
T=[(.12,3.34,"चांदनी चौक में","WEDDING & FESTIVAL|SHOPPING?",78),
(3.46,5.36,"ये store","जरूर देखना!",104),
(5.95,8.16,"Chandni Chowk का","ARUN VASTRA|BHANDAR",104),
(10.18,12.05,"Shopping के लिए","इतनी लंबी लाइनें!",104),
(12.32,14.5,"कई बार","घंटों का इंतज़ार",104),
(15.0,17.9,"यहाँ की","भीड़ देखिए!",116),
(20.7,22.1,"सालों का","TRUST",100),
(23.1,25.28,"असली खासियत","COLLECTION",120),
(26.98,30.95,"Collections","WEDDING & FESTIVE WEAR",64),
(31.14,32.4,"Collection","GENTS WEAR",100),
(32.45,33.34,"Gents wear","SHERWANI",100),
(33.4,34.24,"Gents wear","INDO-WESTERN",92),
(34.3,36.4,"Gents wear","KURTA",104),
(36.86,38.8,"Collection","LADIES WEAR",116),
(39.55,44.2,"Ladies wear","LEHENGA",136),
(45.78,48.15,"Fabrics","SAFARI SUIT",116),
(48.96,50.95,"Premium","VIP BOX",132),
(51.44,54.45,"Packaging","CLASSY & PREMIUM",84),
(55.75,56.46,"Try-on","SHERWANI",100),
(56.5,57.56,"Try-on","INDO-WESTERN",92),
(57.6,59.45,"Try-on","KURTA",104),
(59.7,60.83,"शानदार","FABRIC QUALITY",92),
(60.87,64.15,"शानदार","FITTING",100),
(66.55,68.1,"Fabric भी","काफी GENUINE",96),
(69.3,71.05,"आपकी","WEDDING & FESTIVAL|SHOPPING",78),
(71.3,75.0,"एक ही जगह पर","अलग-अलग|COLLECTIONS",92),
(75.3,80.4,"जरूर visit कीजिए","ARUN VASTRA BHANDAR",70)]
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c='<svg class="c {0}" viewBox="0 0 40 40"><path d="M2 38V14Q14 14 14 2H38" /><circle cx="20" cy="20" r="3.4"/></svg>'
clips="".join(f'''
      <div id="t{i}" class="clip tag{" top" if a==34.3 or 36.8<=a<=53 else ""}" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="{2+i%2}">
        <div class="plate" id="p{i}">{"".join(c.format(k) for k in ("tl","tr","bl","br"))}
          <div class="k"><i></i><span>{k}</span><i></i></div>
          <div class="m" style="font-size:{s}px">{"".join(f"<span>{q}</span>" for q in m.replace("&","&amp;").split("|"))}</div>{'<div class="s">Chandni Chowk, Delhi</div>' if i==len(T)-1 else ''}
        </div></div>''' for i,(a,b,k,m,s) in enumerate(T))
tl="".join(f'''
      tl.fromTo("#p{i}",{{opacity:0,y:34,scale:.94}},{{opacity:1,y:0,scale:1,duration:{.22 if b-a<1.4 else .34},ease:"power3.out"}},{a});'''+
 (f'''
      tl.to("#p{i}",{{opacity:0,y:-14,duration:.16,ease:"power2.in"}},{round(b-.17,3)});''' if b-a>1.4 and i<len(T)-1 else '') for i,(a,b,*_) in enumerate(T))
open(f"{P}/index.html","w").write(f'''<!doctype html>
<html lang="hi" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Rozha One"; src: url("assets/fonts/rozha-one-devanagari-400-normal.woff2") format("woff2"); unicode-range: U+0900-097F, U+200C-200D, U+25CC; }}
      @font-face {{ font-family: "Rozha One"; src: url("assets/fonts/rozha-one-latin-400-normal.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2013-2014, U+2018-201D; }}
      @font-face {{ font-family: "Poppins"; font-weight: 600; src: url("assets/fonts/poppins-devanagari-600-normal.woff2") format("woff2"); unicode-range: U+0900-097F, U+200C-200D, U+25CC; }}
      @font-face {{ font-family: "Poppins"; font-weight: 600; src: url("assets/fonts/poppins-latin-600-normal.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2013-2014, U+2018-201D; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; }}
      #cut {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      /* one fixed text zone, bottom edge at y=1250 (Reels safe area) */
      .tag {{ position: absolute; left: 65px; width: 950px; top: 850px; height: 400px; display: flex; align-items: flex-end; justify-content: center; }}
      /* product section (lehenga, boxes): text sits on the empty ceiling so the product stays visible */
      .tag.top {{ top: 285px; align-items: flex-start; }}
      .plate {{ position: relative; max-width: 950px; padding: 26px 58px 28px; text-align: center; background: linear-gradient(160deg, #0f5a38 0%, #0b4a2e 35%, #052617 100%); border: 3px solid #e9c46a; border-radius: 10px; box-shadow: 0 14px 40px rgba(0,0,0,.45), inset 0 0 0 7px #083a24, inset 0 0 0 9px rgba(233,196,106,.55); }}
      .k {{ display: flex; align-items: center; justify-content: center; gap: 16px; font: 600 38px/1.35 "Poppins", sans-serif; color: #fff6dc; white-space: nowrap; }}
      .k i {{ width: 44px; height: 2px; background: #e9c46a; }}
      .m {{ font-family: "Rozha One", serif; line-height: 1.12; letter-spacing: .01em; padding: 4px 0; white-space: nowrap; }}
      .m span {{ display: block; background: linear-gradient(180deg, #fff1b8 8%, #e9c46a 48%, #b9852b 78%, #f6dc8c 100%); -webkit-background-clip: text; background-clip: text; color: transparent; }}
      .s {{ font: 600 36px/1.4 "Poppins", sans-serif; color: #fff6dc; }}
      .c {{ position: absolute; width: 40px; height: 40px; fill: none; stroke: #e9c46a; stroke-width: 2.5; }}
      .c circle {{ fill: #e9c46a; stroke: none; }}
      .tl {{ left: 12px; top: 12px; }} .tr {{ right: 12px; top: 12px; transform: scaleX(-1); }}
      .bl {{ left: 12px; bottom: 12px; transform: scaleY(-1); }} .br {{ right: 12px; bottom: 12px; transform: scale(-1); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="80.4" data-width="1080" data-height="1920">
      <video id="cut" data-start="0" data-duration="80.4" data-track-index="0" src="assets/cut.mp4" muted playsinline></video>
      <audio id="voice" data-start="0" data-duration="78.72" data-track-index="8" src="assets/vo-clean.wav" data-volume="0.82"></audio>
      <audio id="music" data-start="0" data-duration="80.4" data-track-index="9" src="assets/music-bed.wav" data-volume="1"></audio>{clips}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});{tl}
      tl.set({{}}, {{}}, 80.4);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
''')
