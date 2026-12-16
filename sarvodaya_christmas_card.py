"""
Digital Christmas Card - Streamlit app
Risk Management Department - Sarvodaya Development Finance

Run (from the folder that contains this file):
    python -m streamlit run sarvodaya_christmas_card.py

Music:
    Cover  : "We Wish You a Merry Christmas" (traditional, public domain) is sung by a
             synthesised choir generated live in the browser. Optional: put an MP3 named
             "we_wish_you_a_merry_christmas.mp3" next to this script to use a recording.
    Page 2 : after the card turns, soft music-box music plays and a gentle voice reads the
             department's song line by line (browser text-to-speech). Optional: put a SUNG
             recording named "department_song.mp3" next to this script and it will play
             instead, with the lines appearing in time across the recording.
"""

import base64
import os

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Merry Christmas",
    page_icon="🎄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Hide Streamlit chrome and let the card fill the whole screen
st.markdown(
    """
    <style>
      #MainMenu, header, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {display:none !important;}
      .stApp {background: radial-gradient(circle at 50% 0%, #1b0a12 0%, #07140e 70%);}
      .block-container {padding: 0.3rem 0.5rem 0 0.5rem !important; max-width: 100% !important;}
      iframe {border: none; border-radius: 22px; width: 100% !important; height: calc(100vh - 14px) !important;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- optional MP3
MP3_NAME = "we_wish_you_a_merry_christmas.mp3"
mp3_data_uri = ""
mp3_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), MP3_NAME)
if os.path.exists(mp3_path):
    with open(mp3_path, "rb") as f:
        mp3_data_uri = "data:audio/mpeg;base64," + base64.b64encode(f.read()).decode()

SONG_NAME = "department_song.mp3"
song_data_uri = ""
song_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), SONG_NAME)
if os.path.exists(song_path):
    with open(song_path, "rb") as f:
        song_data_uri = "data:audio/mpeg;base64," + base64.b64encode(f.read()).decode()

# ---------------------------------------------------------------- card (HTML)
CARD_HTML = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Great+Vibes&family=Playfair+Display:ital,wght@0,500;0,700;1,500&family=Lato:wght@400;700&display=swap" rel="stylesheet">
<style>
  :root{
    --red:#c1121f; --deep-red:#7a0c1a; --green:#0f6b45; --deep-green:#06311f;
    --gold:#f7c948; --cream:#fff6e0;
  }
  *{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
  html{font-size:clamp(11px,min(2.1vh,3.3vw),21px)}
  html,body{height:100%;background:transparent;font-family:'Lato',sans-serif;overflow:hidden}

  #stage{
    position:relative;width:100%;height:100vh;overflow:hidden;border-radius:22px;
    background:
      radial-gradient(circle at 20% 10%, rgba(255,255,255,.08), transparent 35%),
      linear-gradient(160deg,#0b3d2a 0%,#06281b 45%,#4a0a16 100%);
  }
  canvas#fx{position:absolute;inset:0;z-index:12;pointer-events:none}

  /* ---------- dim-lights overlay ---------- */
  #dim{
    position:absolute;inset:0;z-index:5;pointer-events:none;opacity:0;transition:opacity 1.2s ease;
    background:radial-gradient(circle at 50% 45%, rgba(0,0,0,0) 20%, rgba(0,0,12,.62) 78%, rgba(0,0,10,.85) 100%);
  }
  #stage.dim #dim{opacity:1}
  #stage.dim .bulb{box-shadow:0 0 14px 5px currentColor, 0 0 34px 12px currentColor !important}
  #stage.dim .front,#stage.dim #p2{box-shadow:0 0 70px rgba(247,201,72,.28)}

  /* ---------- fairy lights ---------- */
  #lights{position:absolute;left:0;right:0;top:0;height:90px;z-index:6;pointer-events:none}
  #lights svg{position:absolute;inset:0;width:100%;height:100%}
  .bulb{
    position:absolute;width:12px;height:17px;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;
    background:currentColor;box-shadow:0 0 7px 2px currentColor;
    animation:twinkle 2.4s ease-in-out infinite;transform:translate(-50%,0);
  }
  .bulb::before{content:"";position:absolute;top:-5px;left:2px;width:8px;height:6px;background:#555;border-radius:2px}
  @keyframes twinkle{0%,100%{opacity:1;filter:brightness(1.25)}50%{opacity:.45;filter:brightness(.8)}}

  /* ---------- floating decorations ---------- */
  .float{position:absolute;z-index:2;opacity:.85;animation:bob 5s ease-in-out infinite;font-size:2.2rem}
  @keyframes bob{0%,100%{transform:translateY(0) rotate(-4deg)}50%{transform:translateY(-12px) rotate(4deg)}}

  /* ---------- intro / tap to open ---------- */
  #intro{
    position:absolute;inset:0;z-index:20;display:flex;flex-direction:column;align-items:center;
    justify-content:center;gap:22px;cursor:pointer;text-align:center;
    background:radial-gradient(circle at 50% 45%,#7a0c1a 0%,#2a0610 60%,#12040a 100%);
    transition:opacity .9s ease, transform .9s ease;
  }
  #intro.gone{opacity:0;transform:scale(1.15);pointer-events:none}
  #gift{width:min(230px,34vh);height:min(230px,34vh);animation:pulse 1.8s ease-in-out infinite;filter:drop-shadow(0 0 30px rgba(247,201,72,.6))}
  @keyframes pulse{0%,100%{transform:scale(1) rotate(-2deg)}50%{transform:scale(1.08) rotate(2deg)}}
  #intro h1{font-family:'Great Vibes',cursive;font-weight:400;font-size:3.4rem;color:var(--gold);text-shadow:0 0 18px rgba(247,201,72,.7)}
  #intro p{color:var(--cream);letter-spacing:4px;text-transform:uppercase;font-size:.9rem;animation:blink 1.6s infinite}
  @keyframes blink{50%{opacity:.25}}

  /* ---------- CARD (big, fills the screen) ---------- */
  #card{
    position:absolute;top:86px;bottom:80px;left:0;right:0;margin:0 auto;z-index:10;
    width:min(94vw, calc((100vh - 175px) * .84), 760px);
    perspective:2000px;
    transition:transform 1.4s cubic-bezier(.65,0,.25,1);
  }
  #card.flipped.wide{transform:translateX(50%)}   /* centre the opened spread on wide screens */

  .face{
    position:absolute;inset:0;border-radius:1.1rem;padding:1.4rem 1.2rem;display:flex;flex-direction:column;
    align-items:center;text-align:center;overflow:hidden;
    -webkit-backface-visibility:hidden;backface-visibility:hidden;
  }
  .face::before{content:"";position:absolute;inset:.55rem;border:2px solid rgba(247,201,72,.85);border-radius:.8rem;pointer-events:none;z-index:3}
  .face::after{content:"";position:absolute;inset:.95rem;border:1px dashed rgba(247,201,72,.5);border-radius:.6rem;pointer-events:none;z-index:3}

  /* the cover is a leaf that turns like a real page / greeting card */
  #p1{
    position:absolute;inset:0;z-index:3;transform-style:preserve-3d;transform-origin:left center;
    transition:transform 1.5s cubic-bezier(.6,0,.2,1);
  }
  #card.flipped #p1{transform:rotateY(-180deg)}
  #card.flipped:not(.wide) #p1{opacity:0;transition:transform 1.5s cubic-bezier(.6,0,.2,1),opacity .25s linear 1s}

  .front{
    background:
      radial-gradient(circle at 50% 28%,rgba(255,255,255,.18),transparent 55%),
      linear-gradient(170deg,#d4152a 0%,#9b0e21 55%,#6e0a18 100%);
    color:var(--cream);box-shadow:0 14px 40px rgba(0,0,0,.55);
  }
  .back{ /* inside-left of the card (seen after the turn on wide screens) */
    transform:rotateY(180deg);justify-content:center;gap:.6rem;
    background:radial-gradient(circle at 50% 40%,#1a8a5a 0%,#0b4d33 60%,#06311f 100%);
    color:var(--cream);
  }
  .back .big2{font-size:3.1rem;color:var(--gold);text-shadow:0 0 18px rgba(247,201,72,.6)}
  .back .snow{font-size:5rem;display:inline-block;animation:spin 14s linear infinite;filter:drop-shadow(0 0 14px rgba(255,255,255,.7))}
  .back .tag{font-size:.8rem;letter-spacing:.4em;text-transform:uppercase;color:#ffe9b0}

  #shade{position:absolute;inset:0;z-index:2;border-radius:1.1rem;pointer-events:none;opacity:0;
    background:linear-gradient(90deg,rgba(0,0,0,.6),rgba(0,0,0,0) 70%)}
  #card.flipped #shade{animation:cast 1.5s ease}
  @keyframes cast{0%{opacity:0}35%{opacity:1}100%{opacity:0}}

  #p2{
    z-index:1;padding:1.2rem 1.1rem .9rem;
    background:
      radial-gradient(circle at 50% 0%,rgba(247,201,72,.25),transparent 50%),
      linear-gradient(170deg,#fff8e7 0%,#fdebc2 100%);
    color:#3b1b12;box-shadow:0 14px 40px rgba(0,0,0,.45);
  }

  .script{font-family:'Great Vibes',cursive;font-weight:400;line-height:1}
  .serif{font-family:'Playfair Display',serif}

  /* ----- cover ----- */
  .front .top{font-size:.85rem;letter-spacing:.38em;text-transform:uppercase;color:var(--gold);margin-top:.2rem}
  .front .big{font-size:3.7rem;color:var(--gold);text-shadow:0 3px 0 #7a0c1a,0 0 22px rgba(247,201,72,.65);margin-top:.1rem}
  .front .sub{font-size:1.9rem;color:#ffe9b0}
  .treewrap{position:relative;flex:1;min-height:0;width:100%;margin-top:.3rem}
  .treewrap canvas{position:absolute;inset:0;width:100%;height:100%;filter:drop-shadow(0 8px 12px rgba(0,0,0,.35))}
  .mnote{position:absolute;bottom:25%;font-size:1.7rem;color:var(--gold);opacity:0;text-shadow:0 0 10px rgba(247,201,72,.9);animation:noteup 5s ease-in infinite;animation-play-state:paused;z-index:2}
  .front.singing .mnote{animation-play-state:running}
  @keyframes noteup{0%{transform:translateY(0) rotate(-8deg) scale(.7);opacity:0}15%{opacity:.95}100%{transform:translateY(-9rem) rotate(14deg) scale(1.2);opacity:0}}
  #lyric{font-size:1.2rem;line-height:1.3;min-height:2.6rem;display:flex;align-items:center;justify-content:center;color:#fff3c4;
    text-shadow:0 0 .8rem rgba(247,201,72,.85);transition:opacity .25s ease;font-style:italic;padding:0 .6rem;z-index:4}
  .front .wish{font-size:.9rem;color:#ffe9b0;margin:.1rem 0 .3rem;z-index:4}
  .spark{position:absolute;width:6px;height:6px;border-radius:50%;background:var(--gold);z-index:1;animation:sp 2.6s ease-in-out infinite}
  @keyframes sp{0%,100%{opacity:0;transform:scale(.3)}50%{opacity:1;transform:scale(1.4)}}

  /* ----- page 2 (animated song) ----- */
  .orn{position:absolute;top:.55rem;height:var(--len);width:2px;transform-origin:top center;animation:swingo 3.2s ease-in-out infinite alternate;z-index:4}
  .orn i{display:block;width:1px;height:100%;background:#b89a4a;margin:0 auto}
  .orn b{position:absolute;left:50%;top:var(--len);width:1.5rem;height:1.5rem;margin-left:-.75rem;border-radius:50%;
    background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.9) 0,var(--c1) 32%,var(--c2) 100%);box-shadow:0 0 .7rem var(--c1)}
  .orn b::before{content:"";position:absolute;left:50%;top:-.28rem;width:.5rem;height:.3rem;margin-left:-.25rem;background:#e0b23a;border-radius:2px}
  @keyframes swingo{from{transform:rotate(-10deg)}to{transform:rotate(10deg)}}

  .p2head{margin-top:2.2rem}
  .title2{font-size:3rem;background:linear-gradient(90deg,#c1121f,#f7a81b,#0f6b45,#f7a81b,#c1121f);background-size:300% 100%;
    -webkit-background-clip:text;background-clip:text;color:transparent;animation:shine 6s linear infinite}
  @keyframes shine{to{background-position:300% 0}}
  .to{font-size:1rem;font-style:italic;color:var(--deep-red);margin-top:.1rem}
  .divider{margin:.25rem 0 .2rem;font-size:1.05rem;color:var(--green);letter-spacing:.5rem}
  .spin{display:inline-block;animation:spin 6s linear infinite}
  @keyframes spin{to{transform:rotate(360deg)}}

  .song{flex:1;min-height:0;width:100%;overflow-y:auto;scrollbar-width:none;padding:0 .3rem;display:flex;flex-direction:column}
  .song::-webkit-scrollbar{display:none}
  .song-inner{margin:auto 0}
  .rv{opacity:0;transform:translateY(.8rem)}
  .rv.show{animation:rise .9s ease forwards}
  @keyframes rise{from{opacity:0;transform:translateY(.8rem)}to{opacity:1;transform:none}}
  .lab{font-size:.7rem;letter-spacing:.35em;text-transform:uppercase;color:var(--green);font-weight:700;margin:.55rem 0 .15rem}
  .ln{font-family:'Playfair Display',serif;font-size:1.02rem;line-height:1.5;color:#40251b}
  .chorus .ln{color:var(--red);font-weight:700;font-style:italic}

  .sign{width:100%;padding-top:.4rem;position:relative;z-index:4}
  .sign .line{height:2px;background:linear-gradient(90deg,transparent,var(--red),var(--gold),var(--green),transparent);margin-bottom:.45rem}
  .sign .from{font-size:.7rem;letter-spacing:.3em;text-transform:uppercase;color:#8a5a3c}
  .sign .dept{font-family:'Playfair Display',serif;font-weight:700;font-size:1.02rem;color:var(--deep-green);margin-top:.15rem;line-height:1.35}
  .sign.rv{opacity:0}
  .shimmer{background:linear-gradient(100deg,var(--deep-green) 30%,#d4a017 50%,var(--deep-green) 70%);background-size:250% 100%;
    -webkit-background-clip:text;background-clip:text;color:transparent;animation:shine2 3.5s linear infinite}
  @keyframes shine2{from{background-position:250% 0}to{background-position:-50% 0}}

  .corner{position:absolute;font-size:2rem;z-index:2;animation:hop 1.8s ease-in-out infinite}
  .tl{top:3.6rem;left:1.1rem}.tr{top:3.6rem;right:1.1rem;animation-delay:.6s}
  @keyframes hop{0%,100%{transform:translateY(0) rotate(-5deg)}50%{transform:translateY(-.45rem) rotate(5deg)}}
  .pnote{position:absolute;bottom:-1.5rem;font-size:1.5rem;opacity:0;z-index:0;animation:pnoteup 7s linear infinite}
  @keyframes pnoteup{0%{transform:translateY(0) rotate(-10deg);opacity:0}12%{opacity:.7}100%{transform:translateY(-36rem) rotate(15deg);opacity:0}}
  .tw{position:absolute;color:#e0a81a;z-index:0;animation:sp 2.8s ease-in-out infinite}

  /* ---------- controls ---------- */
  #controls{
    position:absolute;left:0;right:0;bottom:14px;z-index:30;display:flex;justify-content:center;
    align-items:center;gap:10px;opacity:0;pointer-events:none;transition:opacity .8s ease .6s;flex-wrap:wrap;
  }
  #stage.opened #controls{opacity:1;pointer-events:auto}
  .btn{
    border:none;cursor:pointer;color:#fff;font-weight:700;font-size:14px;padding:11px 18px;border-radius:30px;
    background:linear-gradient(135deg,#c1121f,#8a0d1b);box-shadow:0 4px 14px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.35);
    border:1px solid rgba(247,201,72,.8);font-family:'Lato',sans-serif;
  }
  .btn.green{background:linear-gradient(135deg,#138a58,#0a4d31)}
  .btn.gold{background:linear-gradient(135deg,#f7c948,#c9972b);color:#4a2a05}
  .btn:active{transform:scale(.95)}
  .btn[disabled]{opacity:.4;cursor:default}
  .dots{display:flex;gap:7px;margin:0 4px}
  .dots i{width:9px;height:9px;border-radius:50%;background:rgba(255,255,255,.35);transition:.3s}
  .dots i.on{background:var(--gold);box-shadow:0 0 8px var(--gold)}
</style>
</head>
<body>
<div id="stage">
  <canvas id="fx"></canvas>
  <div id="dim"></div>
  <div id="lights"></div>

  <div class="float" style="left:1.2%;top:130px;animation-delay:.2s">🔔</div>
  <div class="float" style="right:1.2%;top:160px;animation-delay:1.1s">⭐</div>
  <div class="float" style="left:1.2%;bottom:120px;animation-delay:.7s">🎁</div>
  <div class="float" style="right:1.2%;bottom:110px;animation-delay:1.6s">🦌</div>

  <!-- INTRO -->
  <div id="intro">
    <svg id="gift" viewBox="0 0 200 200">
      <defs>
        <linearGradient id="gg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e5243b"/><stop offset="1" stop-color="#8a0d1b"/></linearGradient>
        <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe27a"/><stop offset="1" stop-color="#d49a1f"/></linearGradient>
      </defs>
      <rect x="30" y="85" width="140" height="95" rx="8" fill="url(#gg)"/>
      <rect x="22" y="65" width="156" height="30" rx="8" fill="#d11a30"/>
      <rect x="92" y="65" width="16" height="115" fill="url(#gold)"/>
      <path d="M100 65 C60 20 20 45 62 65 Z" fill="url(#gold)"/>
      <path d="M100 65 C140 20 180 45 138 65 Z" fill="url(#gold)"/>
      <circle cx="100" cy="64" r="9" fill="#f7c948"/>
      <circle cx="55" cy="125" r="4" fill="#fff" opacity=".6"/><circle cx="140" cy="150" r="5" fill="#fff" opacity=".5"/>
    </svg>
    <h1>A Christmas Surprise</h1>
    <p>✦ Tap to open ✦</p>
  </div>

  <!-- CARD -->
  <div id="card">
    <!-- INSIDE (page 2) : animated heartfelt song -->
    <div class="face" id="p2">
      <div class="orn" style="left:9%;--len:2.2rem;--c1:#e5243b;--c2:#7a0c1a"><i></i><b></b></div>
      <div class="orn" style="left:24%;--len:3.4rem;--c1:#f7c948;--c2:#b07d12;animation-delay:-1.2s"><i></i><b></b></div>
      <div class="orn" style="left:76%;--len:3rem;--c1:#2fbf71;--c2:#0b5a37;animation-delay:-.6s"><i></i><b></b></div>
      <div class="orn" style="left:91%;--len:2.2rem;--c1:#4aa8ff;--c2:#16569a;animation-delay:-2s"><i></i><b></b></div>

      <div class="corner tl">🎄</div><div class="corner tr">🎄</div>
      <span class="pnote" style="left:6%;animation-delay:0s;color:#c1121f">♪</span>
      <span class="pnote" style="left:94%;animation-delay:2.2s;color:#0f6b45">♫</span>
      <span class="pnote" style="left:12%;animation-delay:4.4s;color:#d4a017">♫</span>
      <span class="pnote" style="left:88%;animation-delay:5.6s;color:#c1121f">♪</span>
      <span class="tw" style="left:18%;top:26%;animation-delay:.3s">✦</span>
      <span class="tw" style="left:82%;top:34%;animation-delay:1.4s">✦</span>
      <span class="tw" style="left:10%;top:62%;animation-delay:2.1s">✦</span>
      <span class="tw" style="left:90%;top:70%;animation-delay:.9s">✦</span>

      <div class="p2head">
        <div class="script title2">Merry Christmas</div>
        <div class="to">a song of thanks to every one of you</div>
        <div class="divider"><span class="spin">❄</span> ✦ <span class="spin">❄</span></div>
      </div>

      <div class="song"><div class="song-inner">
        <div class="lab rv" style="--i:0">♪ Verse One ♪</div>
        <div class="ln rv" style="--i:1">Through every season, rain or shine,</div>
        <div class="ln rv" style="--i:2">You stood beside us, line by line.</div>
        <div class="ln rv" style="--i:3">Behind each figure, a family's dream —</div>
        <div class="ln rv" style="--i:4">You guard it well, you are our team.</div>

        <div class="chorus">
          <div class="lab rv" style="--i:5">♪ Chorus ♪</div>
          <div class="ln rv" style="--i:6">So here's to you this Christmas night,</div>
          <div class="ln rv" style="--i:7">May every heart be warm and bright!</div>
          <div class="ln rv" style="--i:8">Merry Christmas, near and far,</div>
          <div class="ln rv" style="--i:9">You are our brightest shining star!</div>
        </div>

        <div class="lab rv" style="--i:10">♪ Verse Two ♪</div>
        <div class="ln rv" style="--i:11">For every smile and helping hand,</div>
        <div class="ln rv" style="--i:12">For every hour, the best you planned,</div>
        <div class="ln rv" style="--i:13">May the New Year bring you joy and cheer —</div>
        <div class="ln rv" style="--i:14">Thank you, dear friends, we hold you dear.</div>
      </div></div>

      <div class="sign rv" style="--i:15" data-say="With love and gratitude, from the Risk Management Department, Sarvodaya Development Finance.">
        <div class="line"></div>
        <div class="from">With love &amp; gratitude</div>
        <div class="dept shimmer">Risk Management Department - Sarvodaya Development Finance</div>
      </div>
    </div>

    <div id="shade"></div>

    <!-- COVER leaf: front = cover, back = inside-left -->
    <div id="p1">
      <div class="face front" id="front">
        <div class="top">Season's Greetings</div>
        <div class="script big">Merry Christmas</div>
        <div class="script sub">&amp; a Happy New Year</div>

        <div class="treewrap">
          <canvas id="treecv"></canvas>
          <span class="mnote" style="left:22%;animation-delay:0s">♪</span>
          <span class="mnote" style="left:38%;animation-delay:1.3s">♫</span>
          <span class="mnote" style="left:55%;animation-delay:2.4s">♪</span>
          <span class="mnote" style="left:70%;animation-delay:.7s">♫</span>
          <span class="mnote" style="left:46%;animation-delay:3.6s">♪</span>
        </div>

        <div id="lyric" class="serif">♪ We wish you a Merry Christmas ♪</div>
        <div class="serif wish">May your days shine as bright as this tree</div>
      </div>

      <div class="face back">
        <div class="snow">❄</div>
        <div class="script big2">Joy to the World</div>
        <div class="tag">Peace · Hope · Love</div>
      </div>
    </div>
  </div>

  <!-- CONTROLS -->
  <div id="controls">
    <button class="btn green" id="back" disabled>⬅ Back</button>
    <div class="dots"><i class="on"></i><i></i></div>
    <button class="btn" id="next">Open card ➜</button>
    <button class="btn gold" id="lightBtn" title="Dim / brighten lights">💡</button>
    <button class="btn gold" id="voiceBtn" title="Read the song aloud on / off">🎤</button>
    <button class="btn gold" id="musicBtn" title="Music on / off">🔊</button>
  </div>
</div>

<audio id="mp3" loop></audio>

<script>
(function(){
  const stage = document.getElementById('stage');
  const card  = document.getElementById('card');
  const front = document.getElementById('front');

  /* ================= FAIRY LIGHTS ================= */
  const lights = document.getElementById('lights');
  const colors = ['#ff3b4e','#ffd23f','#3ddc84','#4aa8ff','#ff8fe0','#ff9a2e'];
  function buildLights(){
    lights.innerHTML = '';
    const W = stage.clientWidth, n = Math.max(14, Math.round(W/34));
    const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
    svg.setAttribute('viewBox','0 0 '+W+' 90'); svg.setAttribute('preserveAspectRatio','none');
    const segs = Math.max(4, Math.round(W/260));
    let d = 'M0 6';
    for(let i=1;i<=segs;i++){ d += ' Q'+(W*(2*i-1)/(2*segs))+' 52 '+(W*i/segs)+' 10'; }
    const p = document.createElementNS('http://www.w3.org/2000/svg','path');
    p.setAttribute('d',d); p.setAttribute('stroke','#1a1a1a'); p.setAttribute('stroke-width','2.5'); p.setAttribute('fill','none');
    svg.appendChild(p); lights.appendChild(svg);
    for(let i=0;i<n;i++){
      const t = i/(n-1), seg = Math.min(segs-1, Math.floor(t*segs)), lt = (t*segs)-seg;
      const y0 = seg===0?6:10;
      const y = (1-lt)*(1-lt)*y0 + 2*(1-lt)*lt*52 + lt*lt*10;
      const b = document.createElement('div');
      b.className = 'bulb';
      b.style.color = colors[i%colors.length];
      b.style.left = (t*100)+'%';
      b.style.top  = (y+1)+'px';
      b.style.animationDelay = (i*0.27)%2.4+'s';
      lights.appendChild(b);
    }
  }
  buildLights(); window.addEventListener('resize', buildLights);

  /* ================= SNOW + CONFETTI ================= */
  const cv = document.getElementById('fx'), cx = cv.getContext('2d');
  let flakes = [], conf = [];
  const confColors = ['#e5243b','#f7c948','#2fbf71','#4aa8ff','#ff8fe0','#ffffff'];
  function sizeCanvas(){ cv.width = stage.clientWidth; cv.height = stage.clientHeight; }
  sizeCanvas(); window.addEventListener('resize', sizeCanvas);
  for(let i=0;i<100;i++) flakes.push({x:Math.random()*cv.width,y:Math.random()*cv.height,r:Math.random()*2.8+.8,s:Math.random()*.9+.4,w:Math.random()*Math.PI*2});
  function burst(){
    for(let k=0;k<2;k++) for(let i=0;i<90;i++){
      conf.push({x:cv.width*(k?0.7:0.3),y:cv.height*0.45,vx:(Math.random()-.5)*14,vy:-Math.random()*14-4,
        r:Math.random()*7+4,c:confColors[i%6],rot:Math.random()*6,vr:(Math.random()-.5)*.4});
    }
  }
  (function loop(){
    cx.clearRect(0,0,cv.width,cv.height);
    cx.fillStyle='rgba(255,255,255,.85)';
    flakes.forEach(f=>{
      f.y+=f.s; f.w+=.02; f.x+=Math.sin(f.w)*.5;
      if(f.y>cv.height){f.y=-5;f.x=Math.random()*cv.width}
      cx.beginPath();cx.arc(f.x,f.y,f.r,0,6.283);cx.fill();
    });
    conf.forEach(p=>{
      p.vy+=.28; p.x+=p.vx; p.y+=p.vy; p.vx*=.99; p.rot+=p.vr;
      cx.save(); cx.translate(p.x,p.y); cx.rotate(p.rot); cx.fillStyle=p.c; cx.fillRect(-p.r/2,-p.r/4,p.r,p.r/2); cx.restore();
    });
    conf = conf.filter(p=>p.y<cv.height+20);
    requestAnimationFrame(loop);
  })();

  /* ================= ROTATING CHRISTMAS TREE ================= */
  const tcv = document.getElementById('treecv'), tcx = tcv.getContext('2d');
  const orbCols = ['#e5243b','#f7c948','#4aa8ff','#b46bff','#ff8fb1','#ffffff'];
  const giftCols = [['#4aa8ff','#ffffff'],['#f7c948','#c1121f'],['#b46bff','#ffffff'],['#2fbf71','#ffe27a']];
  const lightCols = ['#ff3b4e','#ffd23f','#3ddc84','#4aa8ff','#ff8fe0'];
  function fitTree(){
    const dpr = window.devicePixelRatio || 1, w = tcv.clientWidth, h = tcv.clientHeight;
    if(tcv.width !== Math.round(w*dpr) || tcv.height !== Math.round(h*dpr)){ tcv.width = Math.round(w*dpr); tcv.height = Math.round(h*dpr); }
    tcx.setTransform(dpr,0,0,dpr,0,0);
    return [w,h];
  }
  function drawGift(x,y,sz,c){
    tcx.fillStyle = c[0]; tcx.fillRect(x-sz/2, y-sz, sz, sz);
    tcx.fillStyle = c[1]; tcx.fillRect(x-sz*.08, y-sz, sz*.16, sz); tcx.fillRect(x-sz/2, y-sz*.6, sz, sz*.16);
    tcx.beginPath(); tcx.arc(x-sz*.18, y-sz*1.08, sz*.14, 0, 6.3); tcx.arc(x+sz*.18, y-sz*1.08, sz*.14, 0, 6.3); tcx.fill();
  }
  function drawStar(x,y,r,sx){
    tcx.save(); tcx.translate(x,y); tcx.scale(sx,1);
    tcx.shadowColor = '#ffe27a'; tcx.shadowBlur = r*1.8;
    tcx.beginPath();
    for(let i=0;i<10;i++){ const a = -Math.PI/2 + i*Math.PI/5, rr = i%2 ? r*.45 : r; tcx.lineTo(Math.cos(a)*rr, Math.sin(a)*rr); }
    tcx.closePath(); tcx.fillStyle = '#ffe27a'; tcx.fill(); tcx.restore();
  }
  function drawTree(ts){
    const [w,h] = fitTree(); tcx.clearRect(0,0,w,h);
    if(w < 10 || h < 10) return;
    const t = ts/1000*0.8;                       // rotation angle (radians)
    const tilt = .2, cx = w/2, top = h*.1, baseY = h*.79, ground = h*.83, H = baseY-top;
    const R0 = Math.min(w*.3, h*.34), unit = Math.min(w,h);

    // turntable
    const Rt = R0*1.5;
    tcx.fillStyle = 'rgba(0,0,0,.32)'; tcx.beginPath(); tcx.ellipse(cx,ground,Rt,Rt*tilt,0,0,6.3); tcx.fill();
    tcx.strokeStyle = 'rgba(247,201,72,.7)'; tcx.lineWidth = 2; tcx.beginPath(); tcx.ellipse(cx,ground,Rt,Rt*tilt,0,0,6.3); tcx.stroke();
    for(let i=0;i<26;i++){
      const a = -t*1.3 + i/26*6.283, on = Math.sin(ts/260+i) > 0;
      tcx.fillStyle = on ? '#ffd23f' : '#ff3b4e'; tcx.shadowColor = tcx.fillStyle; tcx.shadowBlur = 8;
      tcx.beginPath(); tcx.arc(cx+Math.cos(a)*Rt, ground+Math.sin(a)*Rt*tilt, 2.3, 0, 6.3); tcx.fill();
    }
    tcx.shadowBlur = 0;

    // gifts orbiting the base (back half first)
    const gifts = [0,1,2,3].map(k => ({a: t + k*Math.PI/2 + .4, c: giftCols[k]}));
    const Rg = R0*1.22, gs = unit*.085;
    const drawG = front => gifts.forEach(g => {
      const sn = Math.sin(g.a);
      if((sn > 0) === front) drawGift(cx+Math.cos(g.a)*Rg, ground+sn*Rg*tilt-2, gs*(1+.15*sn), g.c);
    });
    drawG(false);

    // trunk
    tcx.fillStyle = '#6b3b1e'; tcx.fillRect(cx-R0*.09, baseY-4, R0*.18, ground-baseY+R0*.12);

    // tiers (bottom to top)
    const tiers = [[.56,1.0,1.15],[.38,.82,.92],[.18,.60,.68],[0,.36,.40]];
    tiers.forEach(([fa,fb,rk],ti) => {
      const ya = top+fa*H, yb = top+fb*H, Rk = R0*rk, ry = Rk*tilt;
      tcx.beginPath(); tcx.moveTo(cx,ya); tcx.lineTo(cx-Rk,yb); tcx.ellipse(cx,yb,Rk,ry,0,Math.PI,0,true); tcx.closePath();
      const g = tcx.createLinearGradient(0,ya,0,yb); g.addColorStop(0,'#35c77a'); g.addColorStop(1,'#0b6a40');
      tcx.fillStyle = g; tcx.fill();
      const g2 = tcx.createLinearGradient(cx-Rk,0,cx+Rk,0);
      g2.addColorStop(0,'rgba(0,25,10,.55)'); g2.addColorStop(.35,'rgba(0,0,0,0)'); g2.addColorStop(.65,'rgba(0,0,0,0)'); g2.addColorStop(1,'rgba(0,25,10,.55)');
      tcx.fillStyle = g2; tcx.fill();
      // rotating branch streaks
      tcx.lineWidth = 2;
      for(let k=0;k<12;k++){
        const a = t + k*Math.PI/6 + ti, sn = Math.sin(a);
        if(sn > 0){
          tcx.strokeStyle = k%2 ? 'rgba(0,45,20,.35)' : 'rgba(150,255,190,.22)';
          tcx.beginPath(); tcx.moveTo(cx,ya); tcx.lineTo(cx+Math.cos(a)*Rk, yb+sn*ry); tcx.stroke();
        }
      }
      // snowy tips
      tcx.fillStyle = 'rgba(255,255,255,.85)';
      for(let k=0;k<9;k++){
        const a = t + k*2*Math.PI/9 + ti*1.3, sn = Math.sin(a);
        if(sn > .05){ tcx.beginPath(); tcx.arc(cx+Math.cos(a)*Rk, yb+sn*ry, 3.2, 0, 6.3); tcx.fill(); }
      }
      // ornaments on the tier edge
      const n = 6;
      for(let k=0;k<n;k++){
        const a = t + k*2*Math.PI/n + fa*3, sn = Math.sin(a);
        if(sn > 0){
          const bx = cx+Math.cos(a)*Rk*.98, by = yb+sn*ry+unit*.012, br = unit*.024*(.8+.3*sn);
          tcx.fillStyle = orbCols[(k+ti)%6]; tcx.shadowColor = tcx.fillStyle; tcx.shadowBlur = 10;
          tcx.beginPath(); tcx.arc(bx,by,br,0,6.3); tcx.fill(); tcx.shadowBlur = 0;
          tcx.fillStyle = 'rgba(255,255,255,.8)'; tcx.beginPath(); tcx.arc(bx-br*.3,by-br*.3,br*.28,0,6.3); tcx.fill();
        }
      }
    });

    // spiral string of lights (front half only)
    for(let i=0;i<120;i++){
      const f = .07 + i/119*.9, a = t + f*5*6.283, sn = Math.sin(a);
      if(sn <= 0) continue;
      const r = 1.15*R0*f*.9;
      const x = cx+Math.cos(a)*r, y = top+f*H + sn*r*tilt;
      tcx.fillStyle = lightCols[i%5]; tcx.globalAlpha = .55 + .45*Math.sin(ts/190 + i);
      tcx.shadowColor = tcx.fillStyle; tcx.shadowBlur = 9;
      tcx.beginPath(); tcx.arc(x,y,2.6,0,6.3); tcx.fill();
    }
    tcx.globalAlpha = 1; tcx.shadowBlur = 0;

    // star on top (turns with the tree)
    drawStar(cx, top-unit*.015, unit*.055, .25 + .75*Math.abs(Math.cos(t*1.2)));

    drawG(true);
  }
  (function treeLoop(ts){ drawTree(ts||0); requestAnimationFrame(treeLoop); })();

  /* sparkles on the cover */
  for(let i=0;i<16;i++){
    const s = document.createElement('div'); s.className='spark';
    s.style.left = (6+Math.random()*88)+'%'; s.style.top=(3+Math.random()*92)+'%';
    s.style.animationDelay=(Math.random()*2.6)+'s'; front.appendChild(s);
  }

  /* ================= MUSIC ================= */
  const MP3 = "__MP3__";            // optional: recording for the cover (we_wish_you_a_merry_christmas.mp3)
  const SONG_MP3 = "__SONGMP3__";   // optional: sung recording of the department song (department_song.mp3)
  const CHOIR_VOLUME = 1.0;         // raise / lower the choir loudness here
  let musicOn = true, ctx = null, master = null, wet = null, loopTimer = null, started = false, mp3Timer = null, mode = 'cover', buses = [];
  const audioEl = document.getElementById('mp3');
  const songEl = new Audio();

  const N = {D4:293.66,E4:329.63,Fs4:369.99,G4:392.00,A4:440.00,B4:493.88,C5:523.25};
  const SCALE = [196.00,220.00,246.94,261.63,293.66,329.63,369.99,392.00,440.00,493.88,523.25,587.33];
  function thirdBelow(f){ const i = SCALE.findIndex(x=>Math.abs(x-f)<0.5); return i>=2 ? SCALE[i-2] : f/1.25; }
  const Q=1,E=.5,DH=3;
  // [note, beats]  - We Wish You a Merry Christmas (traditional)
  const tune = [
    ['D4',Q],
    ['G4',Q],['G4',E],['A4',E],['G4',E],['Fs4',E],
    ['E4',Q],['E4',Q],['E4',Q],
    ['A4',Q],['A4',E],['B4',E],['A4',E],['G4',E],
    ['Fs4',Q],['D4',Q],['D4',Q],
    ['B4',Q],['B4',E],['C5',E],['B4',E],['A4',E],
    ['G4',Q],['E4',Q],['D4',E],['D4',E],
    ['E4',Q],['A4',Q],['Fs4',Q],['G4',DH]
  ];
  const BEAT = 0.46;
  const AH = [[800,9,3.0],[1150,10,1.8],[2800,12,0.8]];
  const OH = [[420,8,3.0],[800,10,1.5],[2600,12,0.6]];

  function makeImpulse(sec,decay){
    const rate = ctx.sampleRate, len = Math.floor(rate*sec), buf = ctx.createBuffer(2,len,rate);
    for(let c=0;c<2;c++){ const d = buf.getChannelData(c); for(let i=0;i<len;i++) d[i] = (Math.random()*2-1)*Math.pow(1-i/len,decay); }
    return buf;
  }
  function choirVoice(freq,t,dur,level,vowel,out){
    const env = ctx.createGain();
    env.gain.setValueAtTime(0.0001,t);
    env.gain.linearRampToValueAtTime(level,t+0.09);
    env.gain.setValueAtTime(level,t+Math.max(dur-0.05,0.1));
    env.gain.linearRampToValueAtTime(0.0001,t+dur+0.18);
    const src = ctx.createGain(); src.gain.value = 0.33;
    const lfo = ctx.createOscillator(); lfo.frequency.value = 5.0+Math.random()*1.0;
    const lfog = ctx.createGain(); lfog.gain.value = freq*0.006; lfo.connect(lfog);
    [-9,0,9].forEach(c=>{
      const o = ctx.createOscillator(); o.type = 'sawtooth'; o.frequency.value = freq; o.detune.value = c;
      lfog.connect(o.frequency); o.connect(src); o.start(t); o.stop(t+dur+0.35);
    });
    lfo.start(t); lfo.stop(t+dur+0.35);
    vowel.forEach(([f,q,g])=>{
      const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = f; bp.Q.value = q;
      const gg = ctx.createGain(); gg.gain.value = g; src.connect(bp); bp.connect(gg); gg.connect(env);
    });
    env.connect(out);
  }
  function bell(freq,t,dur,lvl,out){
    [[1,1],[2,0.35]].forEach(([m,g])=>{
      const o = ctx.createOscillator(), a = ctx.createGain(); o.type = 'sine'; o.frequency.value = freq*m;
      a.gain.setValueAtTime(0.0001,t); a.gain.exponentialRampToValueAtTime(lvl*g,t+0.02);
      a.gain.exponentialRampToValueAtTime(0.0001,t+Math.max(dur,0.3)+0.5);
      o.connect(a); a.connect(out); o.start(t); o.stop(t+dur+1.2);
    });
  }
  // lyric captions on the cover
  const lyricEl = document.getElementById('lyric');
  const lyricLines = {0:'We wish you a Merry Christmas,',8:'We wish you a Merry Christmas,',16:'We wish you a Merry Christmas',24:'and a Happy New Year!'};
  let lyricTimers = [];
  function showLyric(txt){
    lyricEl.style.opacity = 0;
    setTimeout(()=>{ lyricEl.textContent = '♪ '+txt+' ♪'; lyricEl.style.opacity = 1; }, 230);
  }

  function scheduleTune(start,out,song){
    const beat = song ? BEAT*1.4 : BEAT;
    let t = start;
    lyricTimers.forEach(clearTimeout); lyricTimers = [];
    tune.forEach(([n,b],idx)=>{
      const f = N[n], d = b*beat;
      if(!song){
        choirVoice(f,t,d*0.93,0.30*CHOIR_VOLUME,AH,out);                 // sopranos (melody)
        choirVoice(thirdBelow(f),t,d*0.93,0.22*CHOIR_VOLUME,AH,out);     // altos (harmony)
        choirVoice(f/2,t,d*0.93,0.20*CHOIR_VOLUME,OH,out);               // basses
        bell(f*2,t,d*0.8,0.04*CHOIR_VOLUME,out);                         // soft sparkle
        if(lyricLines[idx]!==undefined){
          const txt = lyricLines[idx];
          lyricTimers.push(setTimeout(()=>showLyric(txt), Math.max(0,(t-ctx.currentTime)*1000)));
        }
      } else {                                                           // gentle music-box backing for the song
        bell(f,t,d*0.9,0.07*CHOIR_VOLUME,out);
        choirVoice(thirdBelow(f),t,d*0.93,0.06*CHOIR_VOLUME,OH,out);
        choirVoice(f/2,t,d*0.93,0.05*CHOIR_VOLUME,OH,out);
      }
      t += d;
    });
    return t - start;
  }
  function newBus(){ const g = ctx.createGain(); g.connect(master); g.connect(wet); buses.push(g); return g; }
  function loopSynth(){
    if(!ctx || mode==='off') return;
    const len = scheduleTune(ctx.currentTime+0.15, newBus(), mode==='song');
    loopTimer = setTimeout(loopSynth,(len+(mode==='song'?2.0:1.4))*1000);
  }
  function switchMode(m){
    if(m===mode) return; mode = m;
    if(MP3){
      if(m==='off') audioEl.pause();
      else { audioEl.volume = (m==='song') ? 0.25 : 0.85; if(musicOn) audioEl.play().catch(()=>{}); }
      return;
    }
    if(!ctx) return;
    clearTimeout(loopTimer); lyricTimers.forEach(clearTimeout);
    buses.forEach(b=>b.gain.setTargetAtTime(0.0001,ctx.currentTime,0.2)); buses = [];
    if(m!=='off') loopTimer = setTimeout(loopSynth,500);
  }
  function startMusic(){
    if(started) return; started = true;
    front.classList.add('singing');
    if(MP3){
      audioEl.src = MP3; audioEl.volume = 0.85; audioEl.play().catch(()=>{});
      let k = 0; const keys = Object.keys(lyricLines);
      mp3Timer = setInterval(()=>{ showLyric(lyricLines[keys[k%keys.length]]); k++; }, 3600);
    } else {
      const AC = window.AudioContext || window.webkitAudioContext;
      ctx = new AC();
      master = ctx.createGain(); master.gain.value = 0.9;
      const comp = ctx.createDynamicsCompressor();
      master.connect(comp); comp.connect(ctx.destination);
      const rev = ctx.createConvolver(); rev.buffer = makeImpulse(2.4,2.6);
      wet = ctx.createGain(); wet.gain.value = 0.35; wet.connect(rev); rev.connect(master);
      if(ctx.state==='suspended') ctx.resume();
      loopSynth();
    }
  }
  function setMusic(on){
    musicOn = on; document.getElementById('musicBtn').textContent = on ? '🔊' : '🔇';
    front.classList.toggle('singing', on);
    songEl.muted = !on;
    if(MP3){ (on && mode!=='off') ? audioEl.play().catch(()=>{}) : audioEl.pause(); }
    else if(master){ master.gain.setTargetAtTime(on?0.9:0.0001, ctx.currentTime, 0.1); }
  }
  document.getElementById('musicBtn').onclick = ()=> setMusic(!musicOn);

  /* ================= THE SONG ON PAGE 2 (read aloud / sung) ================= */
  const hasTTS = ('speechSynthesis' in window) && ('SpeechSynthesisUtterance' in window);
  let voiceOn = true, seqToken = 0, seqTimer = null;
  const voiceBtn = document.getElementById('voiceBtn');
  if(!hasTTS || SONG_MP3) voiceBtn.style.display = 'none';
  voiceBtn.onclick = ()=>{ voiceOn = !voiceOn; voiceBtn.textContent = voiceOn ? '🎤' : '🤐'; if(!voiceOn && hasTTS) speechSynthesis.cancel(); };
  if(hasTTS) speechSynthesis.onvoiceschanged = ()=>{};
  function pickVoice(){
    const v = speechSynthesis.getVoices().filter(x=>/^en/i.test(x.lang));
    return v.find(x=>/(female|zira|samantha|aria|jenny|libby|sonia|google uk english female|karen|moira|tessa)/i.test(x.name)) || v[0] || null;
  }
  function sayThen(text,cb){
    if(!hasTTS || !voiceOn){ setTimeout(cb, 1900); return; }
    let done = false, fb = null;
    const fin = ()=>{ if(done) return; done = true; clearTimeout(fb); cb(); };
    const u = new SpeechSynthesisUtterance(text);
    const v = pickVoice(); if(v){ u.voice = v; u.lang = v.lang; } else u.lang = 'en-US';
    u.rate = 0.82; u.pitch = 1.2; u.volume = 1;
    u.onend = fin; u.onerror = fin;
    fb = setTimeout(fin, text.length*115 + 1800);
    speechSynthesis.speak(u);
  }
  function stopSong(){
    seqToken++; clearTimeout(seqTimer); songEl.pause();
    if(hasTTS) speechSynthesis.cancel();
    document.querySelectorAll('#p2 .rv').forEach(e=>e.classList.remove('show'));
  }
  function playSong(){
    stopSong(); const token = seqToken;
    const items = [...document.querySelectorAll('#p2 .rv')];
    if(SONG_MP3){                                   // a real sung recording: lines appear evenly across it
      songEl.src = SONG_MP3; songEl.muted = !musicOn; songEl.volume = 1;
      songEl.onloadedmetadata = ()=>{
        if(token!==seqToken) return;
        const dur = isFinite(songEl.duration) ? songEl.duration : 40;
        const gap = Math.max(1200,(dur-4)/items.length*1000); let i = 0;
        (function s(){ if(token!==seqToken||i>=items.length) return; items[i++].classList.add('show'); seqTimer = setTimeout(s,gap); })();
      };
      songEl.play().catch(()=>{});
      return;
    }
    let k = 0;                                      // otherwise: a soft voice reads each line as it appears
    (function step(){
      if(token!==seqToken || k>=items.length) return;
      const el = items[k++]; el.classList.add('show');
      if(el.classList.contains('lab')){ seqTimer = setTimeout(step,900); return; }
      const say = el.dataset.say || el.textContent.trim();
      sayThen(say,()=>{ if(token===seqToken) seqTimer = setTimeout(step,350); });
    })();
  }

  /* ================= OPEN / PAGE TURN / DIM ================= */
  document.getElementById('intro').addEventListener('click', function(){
    this.classList.add('gone');
    stage.classList.add('opened');
    setTimeout(()=>stage.classList.add('dim'), 700);
    startMusic();
  });

  const back = document.getElementById('back'), next = document.getElementById('next');
  const dots = document.querySelectorAll('.dots i');
  function go(p){
    const wide = stage.clientWidth >= card.offsetWidth*2 + 40;
    card.classList.toggle('wide', wide);
    card.classList.toggle('flipped', p===1);
    dots.forEach((d,i)=>d.classList.toggle('on',i===p));
    back.disabled = p===0; next.disabled = p===1;
    next.textContent = p===0 ? 'Open card ➜' : 'Next ➜';
    if(p===1){
      setTimeout(burst, 800);
      switchMode(SONG_MP3 ? 'off' : 'song');
      setTimeout(()=>{ if(card.classList.contains('flipped')) playSong(); }, 1600);
    } else {
      stopSong(); switchMode('cover');
    }
  }
  next.onclick = ()=>go(1); back.onclick = ()=>go(0);
  document.getElementById('lightBtn').onclick = ()=> stage.classList.toggle('dim');

  let sx = null;
  card.addEventListener('touchstart',e=>{sx=e.touches[0].clientX},{passive:true});
  card.addEventListener('touchend',e=>{
    if(sx===null) return; const dx = e.changedTouches[0].clientX - sx;
    if(dx<-40) go(1); else if(dx>40) go(0); sx=null;
  });
})();
</script>
</body>
</html>
"""

card_html = CARD_HTML.replace("__MP3__", mp3_data_uri).replace("__SONGMP3__", song_data_uri)
if hasattr(st, "iframe"):          # newer Streamlit (components.html is deprecated)
    st.iframe(card_html, height=900)
else:                              # older Streamlit
    components.html(card_html, height=900, scrolling=False)
