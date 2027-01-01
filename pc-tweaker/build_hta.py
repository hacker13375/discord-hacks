#!/usr/bin/env python3
"""
Generate PC-Tweaker.hta from tweaks.py.

The .hta is a self-contained Windows app: double-click it and it runs via the
built-in mshta.exe (no Python, no install, no build step). This script just
injects the 155 tweak definitions into the HTA template as JSON, so the data
has a single source of truth.
"""
import json
import os
import tweaks as m

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "PC-Tweaker.hta")

# Long-running one-shot actions get launched async (don't freeze the UI).
LONG = {
    "Run Disk Cleanup", "SFC system file check", "DISM component cleanup",
    "Clear all event logs", "Clear Windows Update cache", "Remove Windows.old",
    "Uninstall OneDrive",
}


def to_js():
    out = []
    for t in m.TWEAKS:
        d = {"kind": t["kind"], "cat": t["cat"], "name": t["name"],
             "desc": t["desc"], "risk": t["risk"]}
        if t["name"] in LONG:
            d["async"] = True
        if t["kind"] == "reg":
            d["hive"] = t["hive"]
            d["key"] = t["key"]
            d["val"] = t["val"]
            d["vtype"] = t["vtype"]
            d["on"] = t["on"]
            d["off"] = t["off"]
        else:
            d["on"] = t["on"]
            d["off"] = t.get("off", [])
        out.append(d)
    return out


TEMPLATE = r'''<!DOCTYPE html>
<html>
<head>
<meta http-equiv="x-ua-compatible" content="ie=edge">
<meta http-equiv="Content-Type" content="text/html; charset=utf-8">
<title>PC Tweaker</title>
<hta:application id="oHTA"
    applicationname="PC Tweaker"
    border="thin"
    borderstyle="normal"
    caption="yes"
    icon="pc-tweaker.ico"
    maximizebutton="yes"
    minimizebutton="yes"
    scroll="no"
    singleinstance="yes"
    contextmenu="no"
    selection="no" />
<style>
* { box-sizing: border-box; -ms-user-select: none; }
html, body { height: 100%; margin: 0; padding: 0; overflow: hidden;
    font-family: "Segoe UI", Tahoma, sans-serif; background: #0d0e12; color: #e6e8ee; }
#bg { position: fixed; top: 0; left: 0; z-index: 0; }
.app { position: relative; z-index: 1; display: flex; height: 100%; }

/* sidebar */
.sidebar { width: 210px; min-width: 210px; height: 100%; display: flex; flex-direction: column;
    background: rgba(18,20,27,0.82); border-right: 1px solid rgba(255,255,255,0.06); }
.brand { padding: 18px 18px 8px 18px; }
.brand .t { font-size: 20px; font-weight: 700; letter-spacing: .5px; }
.brand .s { font-size: 11px; color: #8a90a0; margin-top: 2px; }
.cats { flex: 1; overflow-y: auto; padding: 8px 8px 8px 8px; }
.cat { display: flex; justify-content: space-between; align-items: center; padding: 9px 12px;
    margin: 2px 0; border-radius: 8px; cursor: pointer; color: #b9bfcc; font-size: 13px;
    border-left: 3px solid transparent; transition: background .12s, color .12s; }
.cat:hover { background: rgba(255,255,255,0.05); color: #fff; }
.cat.active { background: rgba(255,255,255,0.07); color: #fff; }
.cat .n { background: rgba(255,255,255,0.08); border-radius: 10px; padding: 1px 8px; font-size: 11px; color: #cfd3dd; }
.fxbtn { margin: 10px; padding: 11px; border-radius: 10px; text-align: center; cursor: pointer;
    font-weight: 600; font-size: 13px; background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.08); }
.fxbtn:hover { background: rgba(255,255,255,0.1); }

/* main */
.main { flex: 1; display: flex; flex-direction: column; min-width: 0; }
.topbar { display: flex; align-items: center; gap: 10px; padding: 14px 18px; }
.search { flex: 1; background: rgba(18,20,27,0.85); border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px; padding: 10px 14px; color: #fff; font-size: 13px; outline: none; }
.count { font-size: 12px; color: #8a90a0; white-space: nowrap; }
.list { flex: 1; overflow-y: auto; padding: 4px 14px 14px 14px; }

/* card */
.card { display: flex; align-items: center; gap: 12px; padding: 12px 14px; margin: 7px 0;
    background: rgba(24,26,34,0.78); border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px; transition: border-color .12s, transform .06s; }
.card:hover { border-color: rgba(255,255,255,0.16); }
.card .strip { width: 4px; align-self: stretch; border-radius: 4px; background: transparent; }
.card.r-medium .strip { background: #f5a623; }
.card.r-high .strip { background: #ff4d6d; }
.card .body { flex: 1; min-width: 0; }
.card .nm { font-size: 14px; font-weight: 600; }
.card .badge { font-size: 10px; text-transform: uppercase; letter-spacing: .5px; padding: 1px 7px;
    border-radius: 6px; margin-left: 8px; vertical-align: middle; }
.badge.medium { background: rgba(245,166,35,0.18); color: #f5a623; }
.badge.high { background: rgba(255,77,109,0.18); color: #ff6b84; }
.badge.oneshot { background: rgba(120,130,160,0.2); color: #aeb6cc; }
.card .ds { font-size: 12px; color: #868d9e; margin-top: 3px; line-height: 1.4; }

/* toggle */
.toggle { width: 46px; height: 26px; border-radius: 20px; background: rgba(255,255,255,0.12);
    position: relative; cursor: pointer; flex: 0 0 auto; transition: background .15s; }
.toggle .k { position: absolute; top: 3px; left: 3px; width: 20px; height: 20px; border-radius: 50%;
    background: #fff; transition: left .15s; box-shadow: 0 1px 3px rgba(0,0,0,.4); }
.toggle.on .k { left: 23px; }

/* action bar */
.actionbar { display: flex; align-items: center; gap: 10px; padding: 12px 18px;
    background: rgba(18,20,27,0.82); border-top: 1px solid rgba(255,255,255,0.06); }
.btn { padding: 11px 18px; border-radius: 10px; cursor: pointer; font-size: 13px; font-weight: 600;
    border: 1px solid rgba(255,255,255,0.1); background: rgba(255,255,255,0.06); color: #fff; }
.btn:hover { background: rgba(255,255,255,0.12); }
.btn.acc { border: none; }
.btn.acc:hover { filter: brightness(1.1); }
.admin { margin-left: auto; font-size: 12px; }
.admin.no { color: #ff6b84; cursor: pointer; text-decoration: underline; }
.admin.yes { color: #3ddc84; }

/* overlays */
.overlay { position: fixed; z-index: 10; top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(5,6,10,0.68); display: none; align-items: center; justify-content: center; }
.overlay.show { display: flex; }
.panel { width: 560px; max-width: 92%; max-height: 86%; overflow-y: auto; border-radius: 16px;
    background: rgba(22,24,32,0.98); border: 1px solid rgba(255,255,255,0.1); padding: 22px; }
.panel h2 { margin: 0 0 4px 0; font-size: 18px; }
.panel .sub { color: #8a90a0; font-size: 12px; margin-bottom: 16px; }
.sect { font-size: 12px; text-transform: uppercase; letter-spacing: .6px; color: #8a90a0; margin: 16px 0 8px; }
.fxgrid { display: flex; flex-wrap: wrap; gap: 8px; }
.fx { padding: 9px 13px; border-radius: 9px; cursor: pointer; font-size: 13px;
    background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.08); }
.fx:hover { background: rgba(255,255,255,0.1); }
.sw { width: 30px; height: 30px; border-radius: 50%; cursor: pointer; display: inline-block;
    margin-right: 8px; border: 2px solid transparent; }
.row { display: flex; align-items: center; gap: 12px; margin: 10px 0; }
.row label { width: 90px; font-size: 13px; color: #b9bfcc; }
input[type=range] { flex: 1; }
.closebtn { margin-top: 18px; }
.res { font-family: Consolas, monospace; font-size: 12px; white-space: pre-wrap; word-wrap: break-word;
    background: rgba(0,0,0,0.3); border-radius: 10px; padding: 12px; max-height: 320px; overflow-y: auto; }
.res .ok { color: #3ddc84; } .res .fail { color: #ff6b84; }
.rgrp { margin-bottom: 14px; border-radius: 10px; padding: 10px 12px; }
.rgrp.ok { background: rgba(59,220,132,0.08); border: 1px solid rgba(59,220,132,0.25); }
.rgrp.fail { background: rgba(255,107,132,0.09); border: 1px solid rgba(255,107,132,0.3); }
.rgrp .rh { font-weight: 700; font-size: 13px; margin-bottom: 7px; }
.rgrp.ok .rh { color: #3ddc84; } .rgrp.fail .rh { color: #ff6b84; }
.res .note { color: #8a90a0; }

/* toast */
#toast { position: fixed; z-index: 20; right: 18px; bottom: 18px; }
.tm { background: rgba(30,33,43,0.97); border: 1px solid rgba(255,255,255,0.12); color: #fff;
    padding: 12px 16px; border-radius: 10px; margin-top: 8px; font-size: 13px; box-shadow: 0 8px 24px rgba(0,0,0,.4); }

/* scrollbars (IE) */
body { scrollbar-base-color: #2a2d38; scrollbar-arrow-color: #8a90a0; scrollbar-face-color: #2a2d38;
    scrollbar-track-color: #15161c; scrollbar-highlight-color: #2a2d38; scrollbar-shadow-color: #15161c;
    scrollbar-3dlight-color: #2a2d38; scrollbar-darkshadow-color: #15161c; }

/* profiles */
.profiles { display: flex; flex-wrap: wrap; gap: 8px; padding: 0 18px 8px 18px; }
.chip { padding: 7px 14px; border-radius: 20px; cursor: pointer; font-size: 12px; font-weight: 600;
    background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.1); color: #cfd3dd; }
.chip:hover { background: rgba(255,255,255,0.14); color: #fff; }

/* intro splash */
.intro { position: fixed; z-index: 30; top: 0; left: 0; right: 0; bottom: 0; background: #0d0e12;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    animation: introfade 1.7s ease forwards; }
.introttl { font-size: 48px; font-weight: 800; letter-spacing: 1px; color: #fff;
    animation: intropop .9s cubic-bezier(.2,.8,.2,1); }
.introsub { color: #8a90a0; margin-top: 10px; font-size: 14px; animation: intropop 1.15s ease; }
@keyframes introfade { 0% { opacity: 1; } 65% { opacity: 1; } 100% { opacity: 0; visibility: hidden; } }
@keyframes intropop { 0% { opacity: 0; transform: scale(.82); } 100% { opacity: 1; transform: scale(1); } }
</style>
<style>
/* ===================== SLEEK ENHANCEMENT LAYER ===================== */
body { background: radial-gradient(1200px 700px at 70% -10%, #15213a 0%, #0d0e12 55%); }
#dim { position: fixed; top: 0; left: 0; right: 0; bottom: 0; z-index: 0; background: #0a0b0f;
    opacity: 0; pointer-events: none; }

.sidebar { background: linear-gradient(180deg, rgba(20,22,31,0.92), rgba(14,15,22,0.88));
    box-shadow: 1px 0 0 rgba(255,255,255,0.04), 8px 0 30px rgba(0,0,0,0.35); }
.brand { padding-top: 20px; display: flex; align-items: center; }
.logo { margin-right: 11px; flex: 0 0 auto; }
.logo svg { display: block; border-radius: 12px; box-shadow: 0 6px 16px rgba(0,0,0,0.45); }
.brand .t { font-size: 21px; background-image: linear-gradient(90deg, #fff, #cfd6ff);
    -ms-background-clip: text; }
.intrologo { display: block; margin-bottom: 18px; animation: intropop .9s cubic-bezier(.2,.8,.2,1); }
.intrologo svg { border-radius: 19px; box-shadow: 0 16px 48px rgba(0,0,0,0.5); }
.cat { transition: background .14s, color .14s, border-color .14s, padding-left .12s; }
.cat:hover { padding-left: 15px; }
.cat.active { background: linear-gradient(90deg, rgba(255,255,255,0.1), rgba(255,255,255,0.02)); }
.fxbtn { transition: background .14s, box-shadow .14s; }
.fxbtn:hover { box-shadow: 0 6px 18px rgba(0,0,0,0.35); }

.topbar { padding: 16px 18px 10px; }
.search { transition: border-color .14s, box-shadow .14s; }
.search:focus { border-color: rgba(255,255,255,0.28); box-shadow: 0 0 0 3px rgba(120,130,255,0.12); }

.chip { background: linear-gradient(180deg, rgba(255,255,255,0.08), rgba(255,255,255,0.03));
    transition: transform .08s, box-shadow .14s, border-color .14s; }
.chip:hover { transform: translateY(-1px); box-shadow: 0 6px 16px rgba(0,0,0,0.35); }
.chip:active { transform: translateY(0); }

.card { background: linear-gradient(180deg, rgba(30,33,43,0.8), rgba(22,24,32,0.78));
    transition: border-color .14s, transform .09s, box-shadow .14s; position: relative; }
.card:hover { transform: translateY(-2px); border-color: rgba(255,255,255,0.2);
    box-shadow: 0 10px 26px rgba(0,0,0,0.4); }
.card.r-high { border-color: rgba(255,77,109,0.28); }
.card .strip { border-radius: 6px; }

.toggle { background: rgba(255,255,255,0.14); box-shadow: inset 0 1px 3px rgba(0,0,0,0.4);
    transition: background .18s; }
.toggle .k { transition: left .18s cubic-bezier(.3,1.4,.4,1), background .18s; }

/* per-card run status badge */
.cst { flex: 0 0 auto; width: 24px; height: 24px; border-radius: 50%; text-align: center;
    line-height: 24px; font-size: 13px; font-weight: 700; margin-right: 2px; }
.cst.ok { background: rgba(59,220,132,0.16); color: #3ddc84; }
.cst.fail { background: rgba(255,107,132,0.18); color: #ff6b84; }

.actionbar { background: linear-gradient(0deg, rgba(20,22,31,0.95), rgba(16,18,25,0.82));
    box-shadow: 0 -1px 0 rgba(255,255,255,0.05); }
.btn { transition: background .14s, transform .08s, box-shadow .14s, filter .14s;
    background: linear-gradient(180deg, rgba(255,255,255,0.08), rgba(255,255,255,0.03)); }
.btn:hover { transform: translateY(-1px); box-shadow: 0 6px 16px rgba(0,0,0,0.35); }
.btn:active { transform: translateY(0); }
.btn.acc { box-shadow: 0 6px 20px rgba(0,0,0,0.4); }
.btn.acc:hover { filter: brightness(1.12); }
.statusbar { margin-left: auto; font-size: 12px; color: #8a90a0; }
.admin { margin-left: 16px; }

.panel { border-radius: 18px; box-shadow: 0 30px 80px rgba(0,0,0,0.6);
    background: linear-gradient(180deg, rgba(26,28,38,0.99), rgba(20,22,30,0.99)); }
.panel h2 { font-size: 19px; }
.sw { transition: transform .1s, box-shadow .14s; }
.sw:hover { transform: scale(1.12); }
.fx { transition: background .14s, border-color .14s, transform .08s; }
.fx:hover { transform: translateY(-1px); }

input[type=range] { height: 6px; background: rgba(255,255,255,0.12); border-radius: 6px; }
input[type=range]::-ms-track { height: 6px; border: 0; color: transparent; background: transparent; }
input[type=range]::-ms-fill-lower { background: #6b74ff; border-radius: 6px; }
input[type=range]::-ms-fill-upper { background: rgba(255,255,255,0.12); border-radius: 6px; }
input[type=range]::-ms-thumb { width: 16px; height: 16px; border-radius: 50%; background: #fff; }

.tm { background: linear-gradient(180deg, rgba(34,37,48,0.98), rgba(26,28,38,0.98));
    animation: tmin .25s ease; }
@keyframes tmin { 0% { opacity: 0; transform: translateX(20px); } 100% { opacity: 1; transform: translateX(0); } }
.glowbar { height: 3px; width: 100%; flex: 0 0 auto; opacity: .85;
    background: linear-gradient(90deg, transparent, #5865f2, transparent); background-size: 200% 100%;
    animation: glowslide 6s linear infinite; }
@keyframes glowslide { 0% { background-position: 0% 0; } 100% { background-position: 200% 0; } }
.btab { width: 100%; border-collapse: collapse; font-family: "Segoe UI", sans-serif; font-size: 13px; }
.btab th, .btab td { text-align: left; padding: 8px 8px; border-bottom: 1px solid rgba(255,255,255,0.08); }
.btab th { color: #8a90a0; font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: .4px; }
.btab td:first-child { color: #b9bfcc; }
.btab td { font-weight: 600; }
.bargrp { margin: 12px 0; }
.barlbl { font-size: 12px; color: #8a90a0; margin-bottom: 4px; }
.barrow { display: flex; align-items: center; gap: 8px; margin: 4px 0; }
.bcap { width: 48px; font-size: 11px; color: #8a90a0; }
.bar { flex: 1; height: 15px; background: rgba(255,255,255,0.07); border-radius: 8px; overflow: hidden; }
.fillb { height: 100%; background: #6b7280; border-radius: 8px; transition: width .4s ease; }
.filla { height: 100%; background: #5865f2; border-radius: 8px; transition: width .4s ease; }
.bval { width: 56px; text-align: right; font-size: 12px; font-weight: 700; }
</style>
</head>
<body>
<canvas id="bg"></canvas>
<div id="dim"></div>
<div class="intro" id="intro">
  <span class="intrologo"><svg viewBox="0 0 48 48" width="84" height="84">
    <rect id="logobg2" x="3" y="3" width="42" height="42" rx="12" fill="#5865f2" />
    <rect x="3" y="3" width="42" height="21" rx="12" fill="#ffffff" fill-opacity="0.12" />
    <g stroke="#fff" stroke-width="3.2" stroke-linecap="round">
      <line x1="13" y1="17" x2="35" y2="17" /><line x1="13" y1="24" x2="35" y2="24" /><line x1="13" y1="31" x2="35" y2="31" /></g>
    <g fill="#fff"><circle cx="29" cy="17" r="4" /><circle cx="18" cy="24" r="4" /><circle cx="32" cy="31" r="4" /></g>
  </svg></span>
  <div class="introttl">PC&nbsp;Tweaker</div><div class="introsub">155 tweaks &middot; one click</div></div>
<div class="app">
  <div class="sidebar">
    <div class="brand">
      <span class="logo"><svg viewBox="0 0 48 48" width="36" height="36">
        <rect id="logobg1" x="3" y="3" width="42" height="42" rx="12" fill="#5865f2" />
        <rect x="3" y="3" width="42" height="21" rx="12" fill="#ffffff" fill-opacity="0.12" />
        <g stroke="#fff" stroke-width="3.2" stroke-linecap="round">
          <line x1="13" y1="17" x2="35" y2="17" /><line x1="13" y1="24" x2="35" y2="24" /><line x1="13" y1="31" x2="35" y2="31" /></g>
        <g fill="#fff"><circle cx="29" cy="17" r="4" /><circle cx="18" cy="24" r="4" /><circle cx="32" cy="31" r="4" /></g>
      </svg></span>
      <div class="btext"><div class="t">PC Tweaker</div><div class="s" id="brandsub">155 tweaks</div></div>
    </div>
    <div class="cats" id="cats"></div>
    <div class="fxbtn" id="openbench" style="margin-bottom:0">&#128202; Benchmark FPS</div>
    <div class="fxbtn" id="openfx">&#9881; Customize look</div>
  </div>
  <div class="main">
    <div class="glowbar" id="glowbar"></div>
    <div class="topbar">
      <input class="search" id="search" placeholder="Filter tweaks..." />
      <span class="count" id="count"></span>
      <div class="btn" id="selall">Select all</div>
      <div class="btn" id="clearall">Clear</div>
    </div>
    <div class="profiles" id="profiles"></div>
    <div class="list" id="list"></div>
    <div class="actionbar">
      <div class="btn acc" id="apply">Apply selected</div>
      <div class="btn" id="revert">Revert selected</div>
      <div class="btn" id="backup">Backup registry</div>
      <div class="btn" id="restore">Restore point</div>
      <span class="statusbar" id="statusbar"></span>
      <span class="admin" id="admin"></span>
    </div>
  </div>
</div>

<!-- Customize overlay -->
<div class="overlay" id="fxov">
  <div class="panel">
    <h2>Customize look</h2>
    <div class="sub">Live background &amp; theme. Saved automatically.</div>
    <div class="sect">Background effect</div>
    <div class="fxgrid" id="fxlist"></div>
    <div class="sect">Accent color</div>
    <div id="swlist"></div>
    <div class="row" style="margin-top:10px"><label>Custom</label>
      <input class="search" id="hex" style="flex:1" placeholder="#rrggbb" maxlength="7" />
      <div class="btn" id="hexset">Set</div></div>
    <div class="sect">Motion</div>
    <div class="row"><label>Speed</label><input type="range" id="speed" min="0" max="30" value="10" /></div>
    <div class="row"><label>Density</label><input type="range" id="density" min="3" max="20" value="10" /></div>
    <div class="row"><label>Dim bg</label><input type="range" id="dimr" min="0" max="80" value="0" /></div>
    <div class="row"><label>Glow</label><div class="toggle on" id="glow"><div class="k"></div></div></div>
    <div class="row"><label>Perf mode</label><div class="toggle" id="perf"><div class="k"></div></div>
      <span class="note" style="font-size:11px">fewer particles, caps at ~30fps</span></div>
    <div class="btn acc closebtn" id="closefx">Done</div>
  </div>
</div>

<!-- Benchmark overlay -->
<div class="overlay" id="benchov">
  <div class="panel">
    <h2>FPS Benchmark</h2>
    <div class="sub">Measures <b>real</b> in-game FPS before vs after your tweaks, using PresentMon.</div>
    <div class="note" id="pmstatus"></div>
    <div class="sect">Your game</div>
    <div class="row"><label>Process</label>
      <input class="search" id="bproc" style="flex:1" placeholder="e.g. cs2.exe" />
      <div class="btn" id="bdetect">Detect (4s)</div></div>
    <div class="row"><label>Seconds</label><input class="search" id="bdur" style="width:80px" value="20" /></div>
    <div class="row">
      <div class="btn acc" id="bcapbefore">Capture BEFORE</div>
      <div class="btn" id="bcapafter">Capture AFTER</div>
      <div class="btn" id="bclear">Reset</div>
    </div>
    <div class="sect">Results</div>
    <div id="benchres" class="res"></div>
    <div id="benchbars"></div>
    <div class="sect">History</div>
    <div id="benchhist" class="res" style="max-height:150px"></div>
    <div class="note" style="margin-top:8px">Tip: run as admin, start your game, click Detect then Alt-Tab to the game,
      then Capture while actually playing so frames are rendered.</div>
    <div style="display:flex; gap:8px; margin-top:18px">
      <div class="btn" id="benchopen">Open bench folder</div>
      <div class="btn acc" id="closebench" style="flex:1">Close</div>
    </div>
  </div>
</div>

<!-- Results overlay -->
<div class="overlay" id="resov">
  <div class="panel">
    <h2 id="restitle">Results</h2>
    <div class="sub" id="ressub"></div>
    <div class="res" id="resbody"></div>
    <div style="display:flex; gap:8px; margin-top:18px">
      <div class="btn" id="retryfail" style="display:none">Retry failed</div>
      <div class="btn" id="copyres">Copy list</div>
      <div class="btn acc" id="closeres" style="flex:1">Close</div>
    </div>
  </div>
</div>

<div id="toast"></div>

<script type="text/javascript">
var TWEAKS = @@DATA@@;

/* ---------- small helpers ---------- */
var raf = window.requestAnimationFrame || window.msRequestAnimationFrame ||
    function (cb) { return window.setTimeout(function () { cb(+new Date()); }, 16); };
function $(id) { return document.getElementById(id); }
function sh() { return new ActiveXObject("WScript.Shell"); }
function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
function hexToRgba(h, a) {
    h = h.replace("#", "");
    var r = parseInt(h.substring(0, 2), 16), g = parseInt(h.substring(2, 4), 16), b = parseInt(h.substring(4, 6), 16);
    return "rgba(" + r + "," + g + "," + b + "," + a + ")";
}

/* ---------- config / theme ---------- */
var ACCENTS = ["#5865f2", "#00d1b2", "#ff4d6d", "#f5a623", "#8b5cf6", "#22c55e", "#e11d48", "#38bdf8"];
var EFFECTS = [["stars", "\u2726 Stars"], ["network", "\u2b22 Particles"], ["matrix", "\u22ee Matrix"],
    ["snow", "\u2744 Snow"], ["bubbles", "\u25cb Bubbles"], ["aurora", "\u2248 Aurora"],
    ["rain", "\u2591 Rain"], ["fireflies", "\u2727 Fireflies"], ["confetti", "\u2766 Confetti"], ["off", "\u25a2 None"]];
var FX = { mode: "stars", speed: 1.0, density: 1.0, glow: true, accent: "#5865f2", dim: 0.0, perf: false };
var BG = "#0d0e12";
var lastRunByName = {}, lastSummary = "", lastResText = "", lastDir = "on";
var CONFETTI = ["#ff4d6d", "#f5a623", "#22c55e", "#38bdf8", "#8b5cf6", "#ffffff"];
var PROFILES = [
    ["\ud83c\udfae Gaming", ["Enable Game Mode", "Disable Game DVR (user)", "Disable Game DVR (policy)",
        "Hardware-accelerated GPU scheduling", "Max system responsiveness", "Disable network throttling",
        "Games task: GPU priority high", "Games task: CPU priority high", "Games task: scheduling High",
        "Games task: SFIO priority High", "Disable mouse acceleration", "Activate High Performance plan",
        "Disable CPU core parking", "Visual effects: performance", "Disable background apps"]],
    ["\ud83d\udd12 Privacy", ["Disable telemetry", "Disable advertising ID", "Disable tailored experiences",
        "Disable activity feed", "Don't publish user activities", "Don't upload user activities",
        "Disable location sensor", "Disable Cortana", "Disable Bing in Start search", "Disable feedback requests",
        "Disable Start suggestions", "Disable Settings suggestions", "Disable consumer features",
        "Disable Windows Spotlight features", "Disable app-launch tracking", "Disable typing personalisation",
        "Disable Edge telemetry", "Disable online speech recognition", "Disable tips notifications",
        "Disable silent app installs", "Disable DiagTrack telemetry service"]],
    ["\ud83e\uddf9 Debloat", ["Uninstall OneDrive", "Disable consumer features", "Disable Widgets (Win11)",
        "Disable News & Interests (Win10)", "Disable Teams/Chat icon (Win11)", "Disable Store app auto-updates",
        "Disable silent app installs", "Disable pre-installed apps", "Disable OEM pre-installed apps",
        "Clear temp files", "Clear Windows temp", "Empty Recycle Bin", "Disable Xbox services",
        "Disable Retail Demo service", "Clear Prefetch folder"]],
    ["\u26a1 Performance", ["Visual effects: performance", "Zero menu show delay",
        "Disable minimise/maximise animation", "Remove startup app delay", "Disable transparency",
        "Disable taskbar animations", "Prioritise foreground programs", "Disable background apps",
        "Disable SysMain (Superfetch)", "Activate High Performance plan", "Disable hibernation",
        "Disable Fast Startup", "Disable CPU core parking"]],
    ["\u2b50 Safe essentials", ["Show file extensions", "Show hidden files", "Open Explorer to This PC",
        "Disable telemetry", "Disable advertising ID", "Disable Start suggestions", "Disable consumer features",
        "Zero menu show delay", "Remove startup app delay", "Dark mode (apps)", "Dark mode (system)",
        "Disable Update delivery (P2P)"]]
];

function cfgPath() {
    try {
        var base = sh().ExpandEnvironmentStrings("%USERPROFILE%") + "\\PCTweaker";
        return base + "\\config.json";
    } catch (e) { return null; }
}
function loadCfg() {
    try {
        var p = cfgPath(); if (!p) return;
        var fso = new ActiveXObject("Scripting.FileSystemObject");
        if (!fso.FileExists(p)) return;
        var f = fso.OpenTextFile(p, 1); var txt = f.ReadAll(); f.Close();
        var c = eval("(" + txt + ")");
        if (c.mode) FX.mode = c.mode;
        if (c.accent) FX.accent = c.accent;
        if (c.speed != null) FX.speed = c.speed;
        if (c.density != null) FX.density = c.density;
        if (c.glow != null) FX.glow = c.glow;
        if (c.dim != null) FX.dim = c.dim;
        if (c.perf != null) FX.perf = c.perf;
    } catch (e) {}
}
function saveCfg() {
    try {
        var base = sh().ExpandEnvironmentStrings("%USERPROFILE%") + "\\PCTweaker";
        sh().Run('cmd /c if not exist "' + base + '" mkdir "' + base + '"', 0, true);
        var fso = new ActiveXObject("Scripting.FileSystemObject");
        var f = fso.CreateTextFile(base + "\\config.json", true);
        f.Write('{"mode":"' + FX.mode + '","accent":"' + FX.accent + '","speed":' + FX.speed +
            ',"density":' + FX.density + ',"glow":' + (FX.glow ? "true" : "false") +
            ',"dim":' + FX.dim + ',"perf":' + (FX.perf ? "true" : "false") + '}');
        f.Close();
    } catch (e) {}
}

var dynSheet = null;
try { dynSheet = document.createStyleSheet(); } catch (e) {}
function applyAccent() {
    if (!dynSheet) return;
    var a = FX.accent;
    dynSheet.cssText =
        ".btn.acc{background:" + a + ";}" +
        ".cat.active{border-left-color:" + a + ";}" +
        ".toggle.on{background:" + a + ";}" +
        ".sw.sel{border-color:#fff;box-shadow:0 0 0 3px " + hexToRgba(a, 0.5) + ";}" +
        ".fx.sel{border-color:" + a + ";background:" + hexToRgba(a, 0.18) + ";}" +
        ".chip:hover{border-color:" + a + ";}" +
        ".introttl{text-shadow:0 0 34px " + hexToRgba(a, 0.7) + ";}" +
        ".glowbar{background:linear-gradient(90deg,transparent," + a + ",transparent);background-size:200% 100%;}" +
        ".filla{background:" + a + ";}" +
        ".brand .t{text-shadow:0 0 18px " + hexToRgba(a, 0.6) + ";}";
    var lb; lb = document.getElementById("logobg1"); if (lb) lb.setAttribute("fill", a);
    lb = document.getElementById("logobg2"); if (lb) lb.setAttribute("fill", a);
}
function applyDim() { try { $("dim").style.opacity = "" + FX.dim; } catch (e) {} }

/* ---------- canvas background ---------- */
var cv, cx, W, H, parts = [], cols = [], mchars = "01<>[]{}#$%*+=/\\|";
function resize() {
    cv.width = W = document.body.clientWidth;
    cv.height = H = document.body.clientHeight;
    rebuild();
}
function clamp(n, lo, hi) { return n < lo ? lo : (n > hi ? hi : n); }
function rebuild() {
    parts = []; cols = [];
    var dens = clamp(FX.density * (FX.perf ? 0.55 : 1), 0.2, 2.0), i, n;
    if (FX.mode === "stars") {
        n = clamp(Math.round(W * H / 6500 * dens), 20, 420);
        for (i = 0; i < n; i++) parts.push({ x: Math.random() * W, y: Math.random() * H, z: Math.random() * 1.6 + 0.5,
            tw: Math.random() * 6.28, vx: (Math.random() - 0.5) * 0.25, vy: (Math.random() - 0.5) * 0.25 });
    } else if (FX.mode === "network") {
        n = clamp(Math.round(W * H / 15000 * dens), 15, 170);
        for (i = 0; i < n; i++) parts.push({ x: Math.random() * W, y: Math.random() * H,
            vx: (Math.random() - 0.5) * 0.7, vy: (Math.random() - 0.5) * 0.7 });
    } else if (FX.mode === "snow") {
        n = clamp(Math.round(W * H / 9000 * dens), 20, 320);
        for (i = 0; i < n; i++) parts.push({ x: Math.random() * W, y: Math.random() * H,
            r: Math.random() * 2.5 + 1, ph: Math.random() * 6.28, vy: Math.random() * 0.6 + 0.4 });
    } else if (FX.mode === "bubbles") {
        n = clamp(Math.round(W * H / 17000 * dens), 10, 150);
        for (i = 0; i < n; i++) parts.push({ x: Math.random() * W, y: Math.random() * H,
            r: Math.random() * 18 + 6, vy: Math.random() * 0.6 + 0.3, ph: Math.random() * 6.28 });
    } else if (FX.mode === "matrix") {
        var c = Math.floor(W / 14);
        for (i = 0; i < c; i++) cols.push(Math.random() * H);
    } else if (FX.mode === "aurora") {
        for (i = 0; i < 5; i++) parts.push({ x: Math.random() * W, y: Math.random() * H,
            r: Math.random() * 220 + 160, a: Math.random() * 6.28, s: Math.random() * 0.01 + 0.004 });
    } else if (FX.mode === "rain") {
        n = clamp(Math.round(W * H / 7000 * dens), 30, 520);
        for (i = 0; i < n; i++) parts.push({ x: Math.random() * W, y: Math.random() * H,
            len: Math.random() * 12 + 8, vy: Math.random() * 6 + 7 });
    } else if (FX.mode === "fireflies") {
        n = clamp(Math.round(W * H / 16000 * dens), 12, 170);
        for (i = 0; i < n; i++) parts.push({ x: Math.random() * W, y: Math.random() * H,
            vx: (Math.random() - 0.5) * 0.4, vy: (Math.random() - 0.5) * 0.4,
            ph: Math.random() * 6.28, r: Math.random() * 2 + 1.5 });
    } else if (FX.mode === "confetti") {
        n = clamp(Math.round(W * H / 14000 * dens), 20, 280);
        for (i = 0; i < n; i++) parts.push({ x: Math.random() * W, y: Math.random() * H,
            w: Math.random() * 6 + 4, h: Math.random() * 10 + 5, vy: Math.random() * 1.5 + 1,
            rot: Math.random() * 6.28, vr: (Math.random() - 0.5) * 0.2, ph: Math.random() * 6.28,
            col: CONFETTI[Math.floor(Math.random() * CONFETTI.length)] });
    }
}
var running = true, lastT = 0;
function frame(ts) {
    if (!running) return;
    ts = ts || +new Date();
    var iv = FX.perf ? 33 : 16;
    if (ts - lastT < iv) { raf(frame); return; }
    lastT = ts;
    var sp = clamp(FX.speed, 0.1, 3.0), i, j, p;
    if (FX.mode === "off") { cx.fillStyle = BG; cx.fillRect(0, 0, W, H); }
    else if (FX.mode === "matrix") {
        cx.fillStyle = "rgba(13,14,18,0.14)"; cx.fillRect(0, 0, W, H);
        cx.fillStyle = FX.accent; cx.font = "13px Consolas";
        for (i = 0; i < cols.length; i++) {
            cx.fillText(mchars.charAt(Math.floor(Math.random() * mchars.length)), i * 14, cols[i]);
            cols[i] += 12 * sp;
            if (cols[i] > H && Math.random() > 0.975) cols[i] = 0;
        }
    } else {
        cx.fillStyle = BG; cx.fillRect(0, 0, W, H);
        if (FX.mode === "stars") {
            for (i = 0; i < parts.length; i++) {
                p = parts[i]; p.tw += 0.03 * sp; var al = 0.35 + 0.6 * Math.abs(Math.sin(p.tw));
                p.x += p.vx * sp * p.z; p.y += p.vy * sp * p.z;
                if (p.x < 0) p.x = W; if (p.x > W) p.x = 0; if (p.y < 0) p.y = H; if (p.y > H) p.y = 0;
                if (FX.glow && p.z > 1.3) { cx.globalAlpha = al * 0.22; cx.fillStyle = FX.accent; cx.fillRect(p.x - 1, p.y - 1, p.z + 2, p.z + 2); }
                cx.globalAlpha = al; cx.fillStyle = "#ffffff"; cx.fillRect(p.x, p.y, p.z, p.z);
            }
            cx.globalAlpha = 1;
        } else if (FX.mode === "network") {
            for (i = 0; i < parts.length; i++) { p = parts[i]; p.x += p.vx * sp; p.y += p.vy * sp;
                if (p.x < 0 || p.x > W) p.vx *= -1; if (p.y < 0 || p.y > H) p.vy *= -1; }
            cx.strokeStyle = FX.accent;
            for (i = 0; i < parts.length; i++) for (j = i + 1; j < parts.length; j++) {
                var dx = parts[i].x - parts[j].x, dy = parts[i].y - parts[j].y, d = dx * dx + dy * dy;
                if (d < 13000) { cx.globalAlpha = (1 - d / 13000) * 0.5; cx.beginPath();
                    cx.moveTo(parts[i].x, parts[i].y); cx.lineTo(parts[j].x, parts[j].y); cx.stroke(); }
            }
            cx.globalAlpha = 1; cx.fillStyle = FX.accent;
            for (i = 0; i < parts.length; i++) { cx.beginPath(); cx.arc(parts[i].x, parts[i].y, 2, 0, 6.2832); cx.fill(); }
        } else if (FX.mode === "snow") {
            cx.fillStyle = "#ffffff";
            for (i = 0; i < parts.length; i++) { p = parts[i]; p.ph += 0.02 * sp; p.y += p.vy * sp; p.x += Math.sin(p.ph) * 0.5;
                if (p.y > H) { p.y = -5; p.x = Math.random() * W; }
                cx.globalAlpha = 0.8; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.2832); cx.fill(); }
            cx.globalAlpha = 1;
        } else if (FX.mode === "bubbles") {
            cx.strokeStyle = FX.accent; cx.lineWidth = 1.5;
            for (i = 0; i < parts.length; i++) { p = parts[i]; p.ph += 0.02 * sp; p.y -= p.vy * sp; p.x += Math.sin(p.ph) * 0.4;
                if (p.y < -30) { p.y = H + 30; p.x = Math.random() * W; }
                cx.globalAlpha = 0.5; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.2832); cx.stroke(); }
            cx.globalAlpha = 1;
        } else if (FX.mode === "aurora") {
            try { cx.globalCompositeOperation = "lighter"; } catch (e) {}
            for (i = 0; i < parts.length; i++) { p = parts[i]; p.a += p.s * sp * 2;
                p.x += Math.cos(p.a) * 0.5 * sp; p.y += Math.sin(p.a * 0.7) * 0.4 * sp;
                if (p.x < -p.r) p.x = W + p.r; if (p.x > W + p.r) p.x = -p.r;
                if (p.y < -p.r) p.y = H + p.r; if (p.y > H + p.r) p.y = -p.r;
                var g = cx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r);
                g.addColorStop(0, hexToRgba(FX.accent, 0.22)); g.addColorStop(1, hexToRgba(FX.accent, 0));
                cx.fillStyle = g; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.2832); cx.fill(); }
            try { cx.globalCompositeOperation = "source-over"; } catch (e) {}
        } else if (FX.mode === "rain") {
            cx.strokeStyle = hexToRgba(FX.accent, 0.5); cx.lineWidth = 1.2;
            for (i = 0; i < parts.length; i++) { p = parts[i]; cx.beginPath();
                cx.moveTo(p.x, p.y); cx.lineTo(p.x, p.y + p.len); cx.stroke();
                p.y += p.vy * sp; if (p.y > H) { p.y = -p.len; p.x = Math.random() * W; } }
        } else if (FX.mode === "fireflies") {
            for (i = 0; i < parts.length; i++) { p = parts[i]; p.ph += 0.04 * sp;
                p.x += p.vx * sp; p.y += p.vy * sp;
                if (p.x < 0) p.x = W; if (p.x > W) p.x = 0; if (p.y < 0) p.y = H; if (p.y > H) p.y = 0;
                var fa = 0.3 + 0.7 * Math.abs(Math.sin(p.ph));
                cx.globalAlpha = fa * 0.3; cx.fillStyle = FX.accent;
                cx.beginPath(); cx.arc(p.x, p.y, p.r * 3, 0, 6.2832); cx.fill();
                cx.globalAlpha = fa; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.2832); cx.fill(); }
            cx.globalAlpha = 1;
        } else if (FX.mode === "confetti") {
            for (i = 0; i < parts.length; i++) { p = parts[i]; p.y += p.vy * sp; p.ph += 0.03 * sp;
                p.x += Math.sin(p.ph) * 0.6; p.rot += p.vr * sp;
                if (p.y > H + 12) { p.y = -12; p.x = Math.random() * W; }
                cx.save(); cx.translate(p.x, p.y); cx.rotate(p.rot); cx.fillStyle = p.col;
                cx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h); cx.restore(); }
        }
    }
    raf(frame);
}

/* ---------- admin ---------- */
function isAdmin() {
    try { return sh().Run("cmd /c net session >nul 2>&1", 0, true) === 0; } catch (e) { return false; }
}
function htaPath() {
    try {
        var cl = oHTA.commandLine, mt = cl.match(/([a-zA-Z]:\\[^"]*?\.hta)/);
        if (mt) return mt[1];
    } catch (e) {}
    try {
        var h = decodeURIComponent(location.href).replace(/^file:\/+/, "").replace(/\//g, "\\");
        return h;
    } catch (e) { return ""; }
}
function restartAdmin() {
    try { new ActiveXObject("Shell.Application").ShellExecute("mshta.exe", '"' + htaPath() + '"', "", "runas", 1);
        window.close(); } catch (e) { alert("Could not elevate: " + e.message); }
}

/* ---------- command engine ---------- */
var DELETE = "__DELETE__";
function regCmd(t, dir) {
    var full = t.hive + "\\" + t.key, v = t[dir];
    if (v === DELETE) return 'reg delete "' + full + '" /v "' + t.val + '" /f';
    return 'reg add "' + full + '" /v "' + t.val + '" /t ' + t.vtype + ' /d "' + v + '" /f';
}
function runOne(cmd, wait) {
    try { return sh().Run("cmd /c " + cmd, 0, wait !== false); } catch (e) { return -1; }
}
function applyTweak(t, dir) {
    if (t.kind === "action" && dir === "off") return { ok: true, note: "no revert" };
    if (t.kind === "reg") { var rc = runOne(regCmd(t, dir), true); return { ok: rc === 0, note: "exit " + rc }; }
    var cmds = t[dir] || [], allok = true, k;
    if (t["async"] && dir === "on") {
        for (k = 0; k < cmds.length; k++) runOne(cmds[k], false);
        return { ok: true, note: "launched" };
    }
    for (k = 0; k < cmds.length; k++) { var r = runOne(cmds[k], true); if (r !== 0) allok = false; }
    return { ok: allok, note: "" };
}
function keysFor(list) {
    var seen = [], i, k, mt;
    for (i = 0; i < list.length; i++) {
        var t = list[i];
        if (t.kind === "reg") { var key = t.hive + "\\" + t.key; if (indexOf(seen, key) < 0) seen.push(key); }
        else {
            var cmds = (t.on || []);
            for (k = 0; k < cmds.length; k++) {
                mt = cmds[k].match(/reg\s+(?:add|delete)\s+"([^"]+)"/i);
                if (mt && indexOf(seen, mt[1]) < 0) seen.push(mt[1]);
            }
        }
    }
    return seen;
}
function indexOf(arr, v) { for (var i = 0; i < arr.length; i++) if (arr[i] === v) return i; return -1; }
function stamp() {
    var d = new Date(), p = function (x) { return (x < 10 ? "0" : "") + x; };
    return d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate()) + "-" + p(d.getHours()) + p(d.getMinutes()) + p(d.getSeconds());
}
function doBackup(list) {
    var keys = keysFor(list);
    if (!keys.length) return null;
    var folder = sh().ExpandEnvironmentStrings("%USERPROFILE%") + "\\PCTweaker\\backups\\" + stamp();
    runOne('mkdir "' + folder + '"', true);
    for (var i = 0; i < keys.length; i++) runOne('reg export "' + keys[i] + '" "' + folder + '\\key_' + i + '.reg" /y', true);
    return folder;
}

/* ---------- selection state & rendering ---------- */
var sel = [];                 // sel[globalIndex] = true/false
for (var qi = 0; qi < TWEAKS.length; qi++) sel.push(false);
var curCat = "All", query = "";

function cats() {
    var o = [], i; for (i = 0; i < TWEAKS.length; i++) if (indexOf(o, TWEAKS[i].cat) < 0) o.push(TWEAKS[i].cat);
    return o;
}
function matches(i) {
    var t = TWEAKS[i];
    if (query) {  // searching ignores category so you find anything fast
        var q = query.toLowerCase();
        return t.name.toLowerCase().indexOf(q) >= 0 || t.desc.toLowerCase().indexOf(q) >= 0 ||
            t.cat.toLowerCase().indexOf(q) >= 0;
    }
    if (curCat === "High risk") return t.risk === "high";
    if (curCat !== "All" && t.cat !== curCat) return false;
    return true;
}
function renderCats() {
    var html = "", list = cats(), i, c, n;
    var mk = function (label, key, count) {
        return '<div class="cat' + (curCat === key ? ' active' : '') + '" data-cat="' + key + '">' +
            '<span>' + label + '</span><span class="n">' + count + '</span></div>';
    };
    var high = 0; for (i = 0; i < TWEAKS.length; i++) if (TWEAKS[i].risk === "high") high++;
    html += mk("All", "All", TWEAKS.length);
    html += mk("\u26a0 High risk", "High risk", high);
    for (c = 0; c < list.length; c++) {
        n = 0; for (i = 0; i < TWEAKS.length; i++) if (TWEAKS[i].cat === list[c]) n++;
        html += mk(list[c], list[c], n);
    }
    $("cats").innerHTML = html;
}
function renderList() {
    var html = "", i, shown = 0;
    for (i = 0; i < TWEAKS.length; i++) {
        if (!matches(i)) continue;
        shown++;
        var t = TWEAKS[i], badge = "";
        if (t.risk === "high") badge = '<span class="badge high">high risk</span>';
        else if (t.risk === "medium") badge = '<span class="badge medium">medium</span>';
        if (t.kind === "action") badge += '<span class="badge oneshot">one-shot</span>';
        var st = lastRunByName[t.name], cst = "";
        if (st) cst = '<div class="cst ' + st + '">' + (st === "ok" ? "\u2713" : "\u2717") + '</div>';
        html += '<div class="card r-' + (t.risk || "none") + '">' +
            '<div class="strip"></div>' +
            '<div class="body"><div class="nm">' + esc(t.name) + badge + '</div>' +
            '<div class="ds">' + esc(t.desc) + '</div></div>' + cst +
            '<div class="toggle' + (sel[i] ? ' on' : '') + '" data-idx="' + i + '"><div class="k"></div></div>' +
            '</div>';
    }
    $("list").innerHTML = html || '<div class="ds" style="padding:30px;text-align:center">No tweaks match your filter.</div>';
    var selc = 0; for (i = 0; i < sel.length; i++) if (sel[i]) selc++;
    $("count").innerHTML = shown + " shown &middot; " + selc + " selected";
    var sb = $("statusbar");
    if (sb) sb.innerHTML = selc + " selected" + (lastSummary ? "  &middot;  " + lastSummary : "");
}

/* ---------- event wiring ---------- */
function onClick(el, fn) { if (el) el.onclick = fn; }
function init() {
    cv = $("bg"); cx = cv.getContext("2d");
    loadCfg(); applyAccent(); applyDim(); resize(); raf(frame);
    window.onresize = resize;
    // pause the animation when the window is not focused (saves CPU)
    window.onblur = function () { running = false; };
    window.onfocus = function () { if (!running) { running = true; lastT = 0; raf(frame); } };

    $("brandsub").innerHTML = TWEAKS.length + " tweaks";
    renderCats(); renderList(); renderProfiles();

    // dismiss intro splash
    window.setTimeout(function () { var el = $("intro"); if (el && el.parentNode) el.parentNode.removeChild(el); }, 1750);

    // category clicks (delegate)
    $("cats").onclick = function () {
        var s = window.event.srcElement; while (s && !s.getAttribute("data-cat")) s = s.parentElement;
        if (s) { curCat = s.getAttribute("data-cat"); renderCats(); renderList(); }
    };
    // toggle clicks (delegate)
    $("list").onclick = function () {
        var s = window.event.srcElement; while (s && !s.getAttribute("data-idx")) s = s.parentElement;
        if (s) { var idx = parseInt(s.getAttribute("data-idx"), 10); sel[idx] = !sel[idx]; renderList(); }
    };
    $("search").onkeyup = function () { query = $("search").value; renderList(); };

    onClick($("selall"), function () { for (var i = 0; i < TWEAKS.length; i++) if (matches(i)) sel[i] = true; renderList(); });
    onClick($("clearall"), function () { for (var i = 0; i < sel.length; i++) sel[i] = false; renderList(); });
    onClick($("apply"), function () { runSelected("on"); });
    onClick($("revert"), function () { runSelected("off"); });
    onClick($("backup"), function () {
        var list = selected(); if (!list.length) { toast("Select some tweaks first."); return; }
        toast("Backing up..."); var f = doBackup(list); toast(f ? "Backed up to " + f : "No registry keys to back up.");
    });
    onClick($("restore"), function () {
        toast("Creating restore point...");
        window.setTimeout(function () {
            var rc = runOne('powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -Command "Enable-ComputerRestore -Drive \'C:\\\'; Checkpoint-Computer -Description \'PC Tweaker\' -RestorePointType MODIFY_SETTINGS"', true);
            toast(rc === 0 ? "Restore point created." : "Failed - System Protection may be off for C:.");
        }, 60);
    });

    // admin badge
    var adm = $("admin");
    if (isAdmin()) { adm.className = "admin yes"; adm.innerHTML = "\u2714 Administrator"; }
    else { adm.className = "admin no"; adm.innerHTML = "\u26a0 Not admin - click to restart elevated"; adm.onclick = restartAdmin; }

    buildFxPanel();
    onClick($("openfx"), function () { $("fxov").className = "overlay show"; });
    onClick($("closefx"), function () { $("fxov").className = "overlay"; saveCfg(); });
    onClick($("closeres"), function () { $("resov").className = "overlay"; });
    // benchmark
    benchStatus(); renderBench();
    onClick($("openbench"), function () { benchStatus(); renderBench(); renderHistory(); $("benchov").className = "overlay show"; });
    onClick($("closebench"), function () { $("benchov").className = "overlay"; });
    onClick($("benchopen"), function () { try { sh().Run('explorer "' + benchDir() + '"', 1, false); } catch (e) {} });
    onClick($("bdetect"), detectFg);
    onClick($("bcapbefore"), function () { capture("before"); });
    onClick($("bcapafter"), function () { capture("after"); });
    onClick($("bclear"), function () { BENCH.before = null; BENCH.after = null; renderBench(); });
    $("benchov").onclick = function () { if (window.event.srcElement === $("benchov")) $("benchov").className = "overlay"; };
    onClick($("copyres"), function () {
        try { window.clipboardData.setData("Text", lastResText); toast("Results copied to clipboard."); }
        catch (e) { toast("Copy not available."); }
    });
    onClick($("retryfail"), function () {
        var names = [], k, i;
        for (k in lastRunByName) if (lastRunByName[k] === "fail") names.push(k);
        if (!names.length) { toast("No failed tweaks to retry."); return; }
        for (i = 0; i < sel.length; i++) sel[i] = false;
        for (i = 0; i < TWEAKS.length; i++) if (indexOf(names, TWEAKS[i].name) >= 0) sel[i] = true;
        renderList(); $("resov").className = "overlay"; runSelected(lastDir);
    });

    // click outside a panel closes the overlay
    $("fxov").onclick = function () { if (window.event.srcElement === $("fxov")) { $("fxov").className = "overlay"; saveCfg(); } };
    $("resov").onclick = function () { if (window.event.srcElement === $("resov")) $("resov").className = "overlay"; };
    // Esc closes any open overlay
    document.onkeydown = function () {
        if (window.event.keyCode === 27) {
            if ($("fxov").className.indexOf("show") >= 0) { $("fxov").className = "overlay"; saveCfg(); }
            if ($("resov").className.indexOf("show") >= 0) $("resov").className = "overlay";
            if ($("benchov").className.indexOf("show") >= 0) $("benchov").className = "overlay";
        }
    };

    try { window.resizeTo(1120, 780); } catch (e) {}
}

function selected() { var o = [], i; for (i = 0; i < TWEAKS.length; i++) if (sel[i]) o.push(TWEAKS[i]); return o; }

function renderProfiles() {
    var h = "", i;
    for (i = 0; i < PROFILES.length; i++) h += '<div class="chip" data-p="' + i + '">' + PROFILES[i][0] + '</div>';
    $("profiles").innerHTML = h;
    $("profiles").onclick = function () {
        var s = window.event.srcElement; while (s && !s.getAttribute("data-p")) s = s.parentElement;
        if (s) applyProfile(PROFILES[parseInt(s.getAttribute("data-p"), 10)]);
    };
}
function applyProfile(prof) {
    var names = prof[1], i, c = 0;
    for (i = 0; i < sel.length; i++) sel[i] = false;
    for (i = 0; i < TWEAKS.length; i++) if (indexOf(names, TWEAKS[i].name) >= 0) { sel[i] = true; c++; }
    curCat = "All"; query = ""; $("search").value = "";
    renderCats(); renderList();
    toast("Selected " + c + " tweaks for " + prof[0] + " - review, then click Apply.");
}

function runSelected(dir) {
    lastDir = dir;
    var list = selected();
    if (!list.length) { toast("Nothing selected. Tick some tweaks first."); return; }
    if (!isAdmin()) { if (!confirm("You are not running as administrator - HKLM/service tweaks will fail.\n\nContinue anyway? (Cancel, then click the admin link to restart elevated.)")) return; }
    var verb = dir === "on" ? "Apply" : "Revert", high = [], i;
    for (i = 0; i < list.length; i++) if (list[i].risk === "high") high.push(list[i].name);
    var warn = high.length ? "\n\nHIGH-RISK selected:\n - " + high.join("\n - ") : "";
    if (!confirm(verb + " " + list.length + " tweak(s)?\nA registry backup is saved first." + warn)) return;

    toast(verb + "ing " + list.length + " tweak(s)...");
    window.setTimeout(function () {
        var folder = doBackup(list), oks = [], fails = [], okc = 0, r, line, txt = [];
        lastRunByName = {};
        for (i = 0; i < list.length; i++) {
            r = applyTweak(list[i], dir);
            lastRunByName[list[i].name] = r.ok ? "ok" : "fail";
            line = "\u2022 " + esc(list[i].name) + (r.note ? ' <span class="note">(' + esc(r.note) + ')</span>' : "");
            txt.push((r.ok ? "[OK]   " : "[FAIL] ") + list[i].name + (r.note ? " (" + r.note + ")" : ""));
            if (r.ok) { okc++; oks.push(line); } else { fails.push(line); }
        }
        lastSummary = verb + "ed: " + okc + " ok" + (fails.length ? ", " + fails.length + " failed" : "");
        lastResText = verb + " results (" + okc + "/" + list.length + "):\r\n" + txt.join("\r\n");
        $("restitle").innerHTML = verb + ": " + okc + " of " + list.length + " succeeded" +
            (fails.length ? ", <span class=\"fail\">" + fails.length + " failed</span>" : "");
        $("ressub").innerHTML = (folder ? "Backup: " + esc(folder) : "No registry backup needed") +
            " &middot; a reboot/sign-out may be needed for some tweaks.";
        var body = "";
        if (fails.length) body += '<div class="rgrp fail"><div class="rh">\u2717 Failed (' + fails.length + ')</div>' +
            fails.join("<br>") + '<div class="note" style="margin-top:8px">Failures are usually because you are ' +
            'not running as administrator, or the setting does not exist on your Windows version.</div></div>';
        if (oks.length) body += '<div class="rgrp ok"><div class="rh">\u2713 Applied (' + oks.length + ')</div>' +
            oks.join("<br>") + '</div>';
        if (!body) body = "Nothing ran.";
        $("resbody").innerHTML = body;
        $("retryfail").style.display = fails.length ? "" : "none";
        renderList();
        $("resov").className = "overlay show";
    }, 60);
}

/* ---------- customize panel ---------- */
function buildFxPanel() {
    var h = "", i;
    for (i = 0; i < EFFECTS.length; i++)
        h += '<div class="fx' + (FX.mode === EFFECTS[i][0] ? ' sel' : '') + '" data-fx="' + EFFECTS[i][0] + '">' + EFFECTS[i][1] + '</div>';
    $("fxlist").innerHTML = h;
    $("fxlist").onclick = function () {
        var s = window.event.srcElement; while (s && !s.getAttribute("data-fx")) s = s.parentElement;
        if (s) { FX.mode = s.getAttribute("data-fx"); rebuild(); buildFxPanel(); saveCfg(); }
    };
    h = "";
    for (i = 0; i < ACCENTS.length; i++)
        h += '<div class="sw' + (FX.accent === ACCENTS[i] ? ' sel' : '') + '" style="background:' + ACCENTS[i] + '" data-acc="' + ACCENTS[i] + '"></div>';
    $("swlist").innerHTML = h;
    $("swlist").onclick = function () {
        var s = window.event.srcElement;
        if (s && s.getAttribute("data-acc")) { FX.accent = s.getAttribute("data-acc"); applyAccent(); buildFxPanel(); saveCfg(); }
    };
    $("speed").value = Math.round(FX.speed * 10);
    $("density").value = Math.round(FX.density * 10);
    $("dimr").value = Math.round(FX.dim * 100);
    $("speed").onchange = function () { FX.speed = this.value / 10; saveCfg(); };
    $("density").onchange = function () { FX.density = this.value / 10; rebuild(); saveCfg(); };
    $("dimr").onchange = function () { FX.dim = this.value / 100; applyDim(); saveCfg(); };
    var g = $("glow"); g.className = "toggle" + (FX.glow ? " on" : "");
    g.onclick = function () { FX.glow = !FX.glow; g.className = "toggle" + (FX.glow ? " on" : ""); saveCfg(); };
    var pf = $("perf"); pf.className = "toggle" + (FX.perf ? " on" : "");
    pf.onclick = function () { FX.perf = !FX.perf; pf.className = "toggle" + (FX.perf ? " on" : ""); rebuild(); saveCfg(); };
    var hx = $("hexset");
    if (hx) hx.onclick = function () {
        var v = $("hex").value; if (v.charAt(0) !== "#") v = "#" + v;
        if (/^#[0-9a-fA-F]{6}$/.test(v)) { FX.accent = v; applyAccent(); buildFxPanel(); saveCfg(); toast("Accent set to " + v); }
        else toast("Enter a hex color like #ff8800");
    };
}

/* ---------- FPS benchmark via PresentMon ---------- */
var BENCH = { before: null, after: null };
function fso() { return new ActiveXObject("Scripting.FileSystemObject"); }
function htaDir() { var p = htaPath(); return p.replace(/[^\\]*$/, ""); }
function pmPath() { return htaDir() + "PresentMon.exe"; }
function benchDir() {
    var d = sh().ExpandEnvironmentStrings("%USERPROFILE%") + "\\PCTweaker\\bench";
    runOne('if not exist "' + d + '" mkdir "' + d + '"', true); return d;
}
function pmExists() { try { return fso().FileExists(pmPath()); } catch (e) { return false; } }
function delFile(p) { try { if (fso().FileExists(p)) fso().DeleteFile(p); } catch (e) {} }
function runBench(cmd, wait) { try { return sh().Run('cmd /c "' + cmd + '"', 0, wait); } catch (e) { return -1; } }

function benchStatus() {
    var el = $("pmstatus"); if (!el) return;
    if (pmExists()) el.innerHTML = '<span class="ok">\u2713 PresentMon.exe found - ready.</span>';
    else el.innerHTML = '<span class="fail">\u2717 PresentMon.exe not found in this app\'s folder.</span> ' +
        "Download the x64 build of PresentMon 1.x from github.com/GameTechDev/PresentMon/releases, " +
        "rename it to PresentMon.exe beside this app (or run get-presentmon.bat). Admin + a running game required.";
}
function detectFg() {
    var d = benchDir(), ps = d + "\\fg.ps1", out = d + "\\fg.txt";
    var s = 'Start-Sleep -Seconds 4\r\nAdd-Type @"\r\nusing System;\r\nusing System.Runtime.InteropServices;\r\n' +
        'public class FG { [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();\r\n' +
        '[DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int p); }\r\n"@\r\n' +
        '$h=[FG]::GetForegroundWindow(); $p=0; [void][FG]::GetWindowThreadProcessId($h,[ref]$p)\r\n' +
        '(Get-Process -Id $p).ProcessName + ".exe"\r\n';
    try { var f = fso().CreateTextFile(ps, true); f.Write(s); f.Close(); } catch (e) { toast("Cannot write helper."); return; }
    delFile(out);
    runBench('powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "' + ps + '" > "' + out + '"', false);
    toast("Switch to your game now - detecting in 4s...");
    window.setTimeout(function () {
        try { var f = fso().OpenTextFile(out, 1), t = f.ReadAll(); f.Close();
            t = t.replace(/[\r\n\s]/g, ""); if (t) { $("bproc").value = t; toast("Detected: " + t); }
            else toast("Could not detect a foreground app."); } catch (e) { toast("Detection failed."); }
    }, 4800);
}
function parseCsv(path) {
    try {
        var f = fso().OpenTextFile(path, 1), txt = f.ReadAll(); f.Close();
        var lines = txt.split(/\r?\n/); if (lines.length < 2) return null;
        var hdr = lines[0].split(","), col = -1, i;
        for (i = 0; i < hdr.length; i++)
            if (hdr[i].toLowerCase().replace(/[^a-z]/g, "").indexOf("betweenpresents") >= 0) col = i;
        if (col < 0) return null;
        var ft = [];
        for (i = 1; i < lines.length; i++) {
            if (!lines[i]) continue; var c = lines[i].split(","); if (c.length <= col) continue;
            var v = parseFloat(c[col]); if (v > 0) ft.push(v);
        }
        if (ft.length < 10) return null;
        ft.sort(function (a, b) { return a - b; });
        var sum = 0; for (i = 0; i < ft.length; i++) sum += ft[i];
        var mean = sum / ft.length, pc = function (q) { return ft[Math.floor(q * (ft.length - 1))]; };
        return { avg: 1000 / mean, low1: 1000 / pc(0.99), low01: 1000 / pc(0.999),
            min: 1000 / ft[ft.length - 1], max: 1000 / ft[0], frames: ft.length };
    } catch (e) { return null; }
}
function capture(which) {
    if (!pmExists()) { benchStatus(); toast("PresentMon.exe not found - see the note."); return; }
    if (!isAdmin()) { toast("Restart as admin first (PresentMon needs it)."); return; }
    var name = $("bproc").value; if (!name) { toast("Enter your game's process name, e.g. cs2.exe"); return; }
    var dur = parseInt($("bdur").value, 10) || 20; if (dur < 3) dur = 3; if (dur > 120) dur = 120;
    var csv = benchDir() + "\\" + which + ".csv"; delFile(csv);
    runBench('"' + pmPath() + '" -process_name ' + name + ' -timed ' + dur +
        ' -output_file "' + csv + '" -terminate_after_timed -stop_existing_session -no_top', false);
    toast("Capturing " + which.toUpperCase() + " for " + dur + "s - play your game now!");
    $("benchres").innerHTML = '<span class="note">Capturing ' + which + "... play for " + dur + "s.</span>";
    window.setTimeout(function () {
        var st = parseCsv(csv);
        if (!st) { $("benchres").innerHTML = '<span class="fail">No frames captured for "' + esc(name) +
            '". Check the game was running & rendering, the name is exact, and you are admin.</span>'; return; }
        BENCH[which] = st; logHistory(which, name, st); renderBench(); renderHistory();
    }, (dur + 4) * 1000);
}
function fmt(n) { return (Math.round(n * 10) / 10).toFixed(1); }
function delta(a, b) {
    if (a == null || b == null) return "";
    var d = b - a, p = a ? (d / a * 100) : 0, cls = d >= 0 ? "ok" : "fail", s = d >= 0 ? "+" : "";
    return '<span class="' + cls + '">' + s + fmt(d) + " (" + s + fmt(p) + "%)</span>";
}
function bar(label, bv, av) {
    var mx = Math.max(bv || 0, av || 0, 1);
    var bw = bv ? Math.round(bv / mx * 100) : 0, aw = av ? Math.round(av / mx * 100) : 0;
    return '<div class="bargrp"><div class="barlbl">' + label + '</div>' +
        '<div class="barrow"><span class="bcap">Before</span><div class="bar"><div class="fillb" style="width:' + bw + '%"></div></div><span class="bval">' + (bv ? fmt(bv) : "-") + '</span></div>' +
        '<div class="barrow"><span class="bcap">After</span><div class="bar"><div class="filla" style="width:' + aw + '%"></div></div><span class="bval">' + (av ? fmt(av) : "-") + '</span></div></div>';
}
function renderBench() {
    var b = BENCH.before, a = BENCH.after;
    var row = function (lbl, key) {
        return "<tr><td>" + lbl + "</td><td>" + (b ? fmt(b[key]) : "-") + "</td><td>" +
            (a ? fmt(a[key]) : "-") + "</td><td>" + (b && a ? delta(b[key], a[key]) : "-") + "</td></tr>";
    };
    var h = '<table class="btab"><tr><th>Metric</th><th>Before</th><th>After</th><th>Change</th></tr>' +
        row("Average FPS", "avg") + row("1% low FPS", "low1") + row("0.1% low FPS", "low01") +
        row("Min FPS", "min") + row("Max FPS", "max") + "</table>";
    if (b) h += '<div class="note" style="margin-top:8px">Before: ' + b.frames + " frames captured.</div>";
    if (a) h += '<div class="note">After: ' + a.frames + " frames captured.</div>";
    if (!b && !a) h = '<span class="note">No captures yet. Enter your game, then Capture BEFORE.</span>';
    $("benchres").innerHTML = h;
    var bars = "";
    if (b || a) bars = bar("Average FPS", b ? b.avg : 0, a ? a.avg : 0) +
        bar("1% low FPS", b ? b.low1 : 0, a ? a.low1 : 0) +
        bar("0.1% low FPS", b ? b.low01 : 0, a ? a.low01 : 0);
    $("benchbars").innerHTML = bars;
}
function logHistory(which, name, st) {
    try {
        var f = fso().OpenTextFile(benchDir() + "\\history.log", 8, true);
        f.WriteLine(new Date().toLocaleString() + "  |  " + which + "  |  " + name +
            "  |  avg " + fmt(st.avg) + "  1% " + fmt(st.low1) + "  0.1% " + fmt(st.low01) + "  (" + st.frames + "f)");
        f.Close();
    } catch (e) {}
}
function renderHistory() {
    var out = [];
    try {
        var p = benchDir() + "\\history.log";
        if (fso().FileExists(p)) {
            var f = fso().OpenTextFile(p, 1), t = f.ReadAll(); f.Close();
            var lines = t.split(/\r?\n/), i;
            for (i = 0; i < lines.length; i++) if (lines[i]) out.push(lines[i]);
        }
    } catch (e) {}
    var last = out.slice(Math.max(0, out.length - 10)), html = "", j;
    for (j = last.length - 1; j >= 0; j--) html += esc(last[j]) + "<br>";
    $("benchhist").innerHTML = html || '<span class="note">No history yet.</span>';
}

/* ---------- toast ---------- */
function toast(msg) {
    var d = document.createElement("div"); d.className = "tm"; d.innerHTML = esc(msg);
    $("toast").appendChild(d);
    window.setTimeout(function () { try { $("toast").removeChild(d); } catch (e) {} }, 3800);
}

window.onload = init;
</script>
</body>
</html>
'''


def main():
    data = json.dumps(to_js(), ensure_ascii=True, separators=(",", ":"))
    html = TEMPLATE.replace("@@DATA@@", data)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("Wrote", OUT)
    print("Tweaks embedded:", len(m.TWEAKS))
    print("File size: %.1f KB" % (len(html) / 1024.0))


if __name__ == "__main__":
    main()
