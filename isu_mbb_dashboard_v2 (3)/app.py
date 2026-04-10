import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os, glob, re, json, hashlib
from datetime import date

st.set_page_config(
    page_title="ISU MBB · Player Load Dashboard",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
html, body, [data-testid="stAppViewContainer"] {
  background: #1a1a2e !important;
  font-family: 'Segoe UI', Arial, sans-serif !important;
}
[data-testid="stSidebar"] {
  background: #16213e !important;
  border-right: 1px solid rgba(200,16,46,0.3) !important;
}
#MainMenu, footer { visibility: hidden; }
[data-testid="stDecoration"] { display: none; }
[data-testid="stHeader"] { display: none !important; }
[data-testid="stSidebarContent"] { padding-top: 0.5rem !important; }
.block-container { padding-top: 0 !important; padding-bottom: 0 !important; max-width: 100% !important; }

.isu-header {
  background: linear-gradient(135deg, #0d0d1a 0%, #1a0a10 50%, #0d0d1a 100%);
  border-bottom: 2px solid #C8102E;
  padding: 22px 32px;
  display: flex; align-items: center; gap: 20px;
  margin: -8rem -4rem 0 -4rem;
}
.isu-logo-circle {
  width: 54px; height: 54px; border-radius: 50%;
  background: #C8102E;
  display: flex; align-items: center; justify-content: center;
  font-weight: 900; font-size: 18px; color: white; letter-spacing: -1px;
  box-shadow: 0 0 20px rgba(200,16,46,0.5); flex-shrink: 0;
}
.isu-header-title h1 { font-size: 22px; font-weight: 800; color: white; margin: 0; }
.isu-header-title p  { font-size: 13px; color: #F1BE48; letter-spacing: 2px; text-transform: uppercase; margin: 2px 0 0; }
.isu-header-right { margin-left: auto; }
.isu-header-right span { font-size: 12px; color: #94a3b8; }

.kpi-row { display: grid; grid-template-columns: repeat(5,1fr); gap: 14px; margin: 20px 0 24px; }
.kpi-card {
  background: #0f3460; border-radius: 12px;
  padding: 16px 20px; border-left: 3px solid #C8102E;
  position: relative; overflow: hidden;
}
.kpi-card::after {
  content: ''; position: absolute; top: -20px; right: -20px;
  width: 80px; height: 80px; border-radius: 50%;
  background: rgba(200,16,46,0.08);
}
.kpi-card.gold { border-left-color: #F1BE48; }
.kpi-card.gold::after { background: rgba(241,190,72,0.08); }
.kpi-label { font-size: 11px; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px; }
.kpi-value { font-size: 26px; font-weight: 800; color: white; line-height: 1; }
.kpi-sub   { font-size: 11px; color: #F1BE48; margin-top: 4px; }

.chart-box {
  background: #16213e; border-radius: 12px;
  padding: 20px; border: 1px solid rgba(200,16,46,0.3); margin-bottom: 18px;
}
.chart-box h3 { font-size: 13px; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 16px; font-weight: 600; }

.player-card { background: #16213e; border-radius: 14px; border: 1px solid rgba(200,16,46,0.3); overflow: hidden; margin-bottom: 16px; }
.player-card-header { background: linear-gradient(135deg, #C8102E, #8a0b1f); padding: 24px 20px; text-align: center; }
.player-avatar {
  width: 72px; height: 72px; border-radius: 50%;
  background: rgba(255,255,255,0.15); margin: 0 auto 12px;
  display: flex; align-items: center; justify-content: center;
  font-size: 28px; font-weight: 900; color: white;
  border: 2px solid rgba(255,255,255,0.3);
}
.player-card-header h2 { font-size: 17px; font-weight: 800; color: white; margin: 0; }
.player-card-body { padding: 20px; }
.stat-row { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.06); }
.stat-row:last-child { border-bottom: none; }
.stat-row .slabel { font-size: 12px; color: #94a3b8; }
.stat-row .sval   { font-size: 14px; font-weight: 700; color: #F1BE48; }

.sb-heading { font-size: 10px; color: #94a3b8; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 700; margin: 12px 0 6px; }
.sb-season  { display: inline-block; background: rgba(200,16,46,0.2); border: 1px solid rgba(200,16,46,0.4); color: #F1BE48; font-size: 11px; font-weight: 700; padding: 2px 10px; border-radius: 12px; margin-bottom: 8px; }

h1,h2,h3,h4 { color: #F1BE48 !important; }
div[data-testid="stMetric"] { background: #0f3460 !important; border-radius: 10px !important; padding: 14px 16px !important; border-left: 3px solid #C8102E !important; }
div[data-testid="stMetric"] label { color: #94a3b8 !important; font-size: 11px !important; text-transform: uppercase; letter-spacing: 1px; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: white !important; font-size: 22px !important; font-weight: 800 !important; }
.stSelectbox label, .stFileUploader label, .stRadio label, .stDateInput label, .stTextInput label { color: #94a3b8 !important; font-size: 11px !important; text-transform: uppercase; letter-spacing: 1px; }
div[data-baseweb="select"] > div { background: #0f3460 !important; border-color: rgba(200,16,46,0.35) !important; color: #e2e8f0 !important; }
input { color: #e2e8f0 !important; }
div[data-baseweb="input"] > div { background: #0f3460 !important; border-color: rgba(200,16,46,0.35) !important; }
.stButton > button { font-weight: 600 !important; font-size: 13px !important; border-radius: 7px !important; }
.stButton > button[kind="primary"] { background: #C8102E !important; border-color: #C8102E !important; color: white !important; }
.stButton > button:not([kind="primary"]) { background: #0f3460 !important; border: 1px solid rgba(200,16,46,0.35) !important; color: #e2e8f0 !important; }
div[data-testid="stExpander"] { background: #0f3460 !important; border: 1px solid rgba(200,16,46,0.25) !important; border-radius: 8px !important; }
div[data-testid="stExpander"] summary { color: #94a3b8 !important; font-size: 12px !important; }
.stSuccess > div { background: rgba(0,184,148,0.12) !important; border-left: 3px solid #00b894 !important; color: #e2e8f0 !important; border-radius: 6px !important; }
.stError   > div { background: rgba(200,16,46,0.12) !important; border-left: 3px solid #C8102E !important; color: #e2e8f0 !important; border-radius: 6px !important; }
.stWarning > div { background: rgba(241,190,72,0.10) !important; border-left: 3px solid #F1BE48 !important; color: #e2e8f0 !important; border-radius: 6px !important; }
.stInfo    > div { background: rgba(68,114,196,0.10) !important; border-left: 3px solid #4472c4 !important; color: #e2e8f0 !important; border-radius: 6px !important; }
[data-testid="stDataFrame"] { border: 1px solid rgba(200,16,46,0.2) !important; border-radius: 10px !important; overflow: hidden; }
[data-testid="stDataFrame"] th { background: rgba(200,16,46,0.18) !important; color: #F1BE48 !important; font-size: 11px !important; text-transform: uppercase; }
hr { border-color: rgba(200,16,46,0.2) !important; }
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #1a1a2e; }
::-webkit-scrollbar-thumb { background: rgba(200,16,46,0.4); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

CARDINAL = "#C8102E"
GOLD     = "#F1BE48"
COLORS   = [CARDINAL, GOLD, "#4ecdc4", "#45b7d1", "#96ceb4", "#ffeaa7",
            "#ff6b6b", "#a29bfe", "#fd79a8", "#00b894", "#e17055", "#74b9ff"]

def hex_to_rgba(h, a=0.15):
    h = h.lstrip("#")
    r,g,b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    return f"rgba({r},{g},{b},{a})"

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

BASE_DIR    = os.path.dirname(__file__)
DATA_DIR    = os.path.join(BASE_DIR, "data")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
os.makedirs(DATA_DIR, exist_ok=True)

DEFAULT_CFG = {
    "dashboard_pw_hash": hash_pw("cyclones"),
    "upload_pw_hash":    hash_pw("cyclones2025"),
    "current_season":    "2025-26",
}

def load_cfg():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE) as f:
                c = json.load(f)
            for k,v in DEFAULT_CFG.items():
                c.setdefault(k,v)
            return c
        except:
            pass
    return DEFAULT_CFG.copy()

def save_cfg(c):
    with open(CONFIG_FILE,"w") as f:
        json.dump(c, f, indent=2)

cfg = load_cfg()

for k,v in [("dashboard_auth",False),("upload_auth",False),("active_season",cfg["current_season"])]:
    if k not in st.session_state:
        st.session_state[k] = v

def season_dir(s):
    safe = re.sub(r'[/\\:*?"<>|]','-',s).replace(" ","_")
    d = os.path.join(DATA_DIR, f"season_{safe}")
    os.makedirs(os.path.join(d,"practice"), exist_ok=True)
    os.makedirs(os.path.join(d,"game"),     exist_ok=True)
    return d

def list_seasons():
    out = []
    for d in sorted(glob.glob(os.path.join(DATA_DIR,"season_*")), reverse=True):
        n = os.path.basename(d).replace("season_","")
        n = re.sub(r"^(\d{4})-(\d{2,4})$", r"\1-\2", n)
        out.append(n)
    return out

def pdir(s): return os.path.join(season_dir(s),"practice")
def gdir(s): return os.path.join(season_dir(s),"game")
def valid_season(s): return bool(re.match(r"^\d{4}-\d{2,4}$",s.strip()))

COL_MAP = {
    "name":"Player","player":"Player",
    "player load (avg)":"Player Load","player load":"Player Load",
    "player load per minute":"Player Load Per Minute",
    "exp ratio":"Exp Ratio","explosive efforts":"Explosive Efforts",
    "total jumps":"Total Jumps",
    "ima jump count med band":"IMA Jump Med","ima jump count high band":"IMA Jump High",
    "estimated distance (mi)":"Estimated Distance","estimated distance":"Estimated Distance",
}

def normalise(df):
    df = df.rename(columns={c:COL_MAP[c.strip().lower()] for c in df.columns if c.strip().lower() in COL_MAP})
    if "Player" in df.columns:
        df["Player"] = df["Player"].str.replace(r"^Iowa State MBB\s*[-–]\s*","",regex=True).str.strip()
    for col in ["Player Load","Player Load Per Minute","Exp Ratio","Explosive Efforts","Total Jumps","Estimated Distance"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.dropna(subset=["Player","Player Load"])

def read_upload(f):
    if f.name.lower().endswith(".csv"):
        return pd.read_csv(f)
    sheets = pd.read_excel(f, sheet_name=None)
    return list(sheets.values())[0] if len(sheets)==1 else sheets

def load_all(folder):
    files = sorted(glob.glob(os.path.join(folder,"*.csv")))
    if not files:
        return None
    dfs = []
    for f in files:
        try:
            dfs.append(pd.read_csv(f))
        except:
            pass
    if not dfs:
        return None
    out = pd.concat(dfs, ignore_index=True).drop_duplicates()
    for col in ["Player Load","Player Load Per Minute","Exp Ratio","Explosive Efforts","Total Jumps","Estimated Distance"]:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    return out.dropna(subset=["Player","Player Load"])

def save_csv(df, folder, name):
    safe = re.sub(r'[/\\:*?"<>|]','_',name)
    if not safe.endswith(".csv"):
        safe += ".csv"
    df.to_csv(os.path.join(folder,safe), index=False)

def get_files(folder):
    return [(os.path.basename(f), os.path.getsize(f))
            for f in sorted(glob.glob(os.path.join(folder,"*.csv")))]

def del_file(folder, fname):
    p = os.path.join(folder, fname)
    if os.path.exists(p):
        os.remove(p)

def theme():
    return dict(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#94a3b8", size=11),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.05)", color="#64748b"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.05)", color="#64748b"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8")),
        margin=dict(t=10,b=10,l=10,r=10),
    )

@st.cache_data(ttl=3)
def get_practice(season): return load_all(pdir(season))
@st.cache_data(ttl=3)
def get_game(season):     return load_all(gdir(season))

# ── LOGIN ─────────────────────────────────────────────────────────────────────
if not st.session_state.dashboard_auth:
    st.markdown("<br><br>", unsafe_allow_html=True)
    _, col_c, _ = st.columns([1,1.2,1])
    with col_c:
        st.markdown("""
        <div style="background:#16213e;border:1px solid rgba(200,16,46,0.35);border-radius:16px;
                    padding:40px 36px;text-align:center;box-shadow:0 8px 40px rgba(200,16,46,0.15);">
          <div style="width:58px;height:58px;border-radius:50%;background:#C8102E;
                      display:flex;align-items:center;justify-content:center;
                      font-weight:900;font-size:18px;color:white;margin:0 auto 16px;
                      box-shadow:0 0 22px rgba(200,16,46,0.5);">ISU</div>
          <div style="font-size:20px;font-weight:800;color:white;margin-bottom:4px;">Iowa State Cyclones</div>
          <div style="font-size:11px;color:#F1BE48;letter-spacing:2px;text-transform:uppercase;margin-bottom:6px;">Men's Basketball</div>
          <div style="font-size:12px;color:#94a3b8;">Player Load Dashboard</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        pwd = st.text_input("", type="password", placeholder="Enter team password")
        if st.button("Enter Dashboard", use_container_width=True, type="primary"):
            if hash_pw(pwd) == cfg["dashboard_pw_hash"]:
                st.session_state.dashboard_auth = True
                st.rerun()
            else:
                st.error("Incorrect password.")
    st.stop()

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div style="padding:14px 0 4px;font-size:15px;font-weight:800;color:white;">ISU Men\'s Basketball</div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:10px;color:#94a3b8;text-transform:uppercase;letter-spacing:2px;margin-bottom:10px;">Player Load Dashboard</div>', unsafe_allow_html=True)
    st.divider()

    st.markdown('<div class="sb-heading">Season</div>', unsafe_allow_html=True)
    seasons = list_seasons()
    if not seasons:
        season_dir(cfg["current_season"])
        seasons = list_seasons()
    active = st.session_state.active_season
    if active not in seasons:
        active = seasons[0]
        st.session_state.active_season = active
    selected = st.selectbox("", seasons,
                            index=seasons.index(active) if active in seasons else 0,
                            key="season_sel", label_visibility="collapsed")
    if selected != st.session_state.active_season:
        st.session_state.active_season = selected
        st.rerun()

    with st.expander("Add New Season"):
        new_s = st.text_input("Format: YYYY-YY (e.g. 2026-27)", key="new_s")
        if st.button("Create", key="btn_create_season"):
            ns = new_s.strip()
            if not valid_season(ns):
                st.error("Use format YYYY-YY e.g. 2026-27")
            elif ns in seasons:
                st.warning("Already exists.")
            else:
                season_dir(ns)
                st.session_state.active_season = ns
                cfg["current_season"] = ns
                save_cfg(cfg)
                st.success(f"Created {ns}")
                st.rerun()

    st.divider()
    st.markdown('<div class="sb-heading">Navigate</div>', unsafe_allow_html=True)
    tab = st.radio("", ["Team Overview","Player Spotlight","Compare Players","Game Analysis"],
                   key="nav", label_visibility="collapsed")
    st.divider()

    st.markdown('<div class="sb-heading">Data Management</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sb-season">{st.session_state.active_season}</div>', unsafe_allow_html=True)

    if not st.session_state.upload_auth:
        up = st.text_input("", type="password", placeholder="Upload password",
                           key="up_pwd", label_visibility="collapsed")
        if st.button("Unlock Uploads", use_container_width=True):
            if hash_pw(up) == cfg["upload_pw_hash"]:
                st.session_state.upload_auth = True
                st.rerun()
            else:
                st.error("Incorrect password")
    else:
        st.success("Uploads unlocked")
        uf = st.file_uploader("Upload export CSV", type=["csv","xlsx","xls"], key="uploader")
        if uf:
            raw = read_upload(uf)
            if isinstance(raw, dict):
                sh = st.selectbox("Sheet", list(raw.keys()), key="sh_sel")
                raw = raw[sh]
            st.markdown('<div class="sb-heading" style="margin-top:6px;">Label this session</div>', unsafe_allow_html=True)
            stype = st.radio("Type", ["Practice","Game"], horizontal=True, key="stype")
            sdate = st.date_input("Date", value=date.today(), key="sdate")
            opp = None
            if stype == "Game":
                opp = st.text_input("Opponent", placeholder="e.g. Baylor", key="sopp")
            can = not (stype=="Game" and not (opp and opp.strip()))
            if not can:
                st.caption("Enter opponent name to save.")
            if st.button("Save Session", disabled=not can, use_container_width=True, type="primary"):
                df = normalise(raw.copy())
                ds = sdate.strftime("%Y-%m-%d")
                df["Date"] = ds
                s = st.session_state.active_season
                if stype == "Practice":
                    df["Session"] = f"Practice {ds}"
                    save_csv(df, pdir(s), f"practice_{ds}")
                    get_practice.clear()
                    st.success(f"Saved · Practice · {ds} · {len(df)} players")
                else:
                    o = opp.strip()
                    df["Opponent"] = o
                    df["Session"] = o
                    save_csv(df, gdir(s), f"game_{o.replace(' ','_')}_{ds}")
                    get_game.clear()
                    st.success(f"Saved · vs {o} · {ds}")
                st.rerun()

        s = st.session_state.active_season
        pf = get_files(pdir(s))
        gf = get_files(gdir(s))
        if pf:
            st.markdown(f'<div class="sb-heading" style="margin-top:8px;">Practices ({len(pf)})</div>', unsafe_allow_html=True)
            for fn,sz in pf:
                c1,c2 = st.columns([3,1])
                c1.caption(f"{fn} ({sz/1024:.1f}KB)")
                if c2.button("Del", key=f"dp_{fn}"):
                    del_file(pdir(s), fn)
                    get_practice.clear()
                    st.rerun()
        if gf:
            st.markdown(f'<div class="sb-heading" style="margin-top:8px;">Games ({len(gf)})</div>', unsafe_allow_html=True)
            for fn,sz in gf:
                c1,c2 = st.columns([3,1])
                c1.caption(f"{fn} ({sz/1024:.1f}KB)")
                if c2.button("Del", key=f"dg_{fn}"):
                    del_file(gdir(s), fn)
                    get_game.clear()
                    st.rerun()
        if st.button("Lock Uploads", use_container_width=True):
            st.session_state.upload_auth = False
            st.rerun()

    st.divider()
    with st.expander("Settings"):
        st.markdown('<div class="sb-heading">Dashboard Password</div>', unsafe_allow_html=True)
        d0 = st.text_input("Current", type="password", key="d0")
        d1 = st.text_input("New",     type="password", key="d1")
        d2 = st.text_input("Confirm", type="password", key="d2")
        if st.button("Update dashboard password", key="upd_d", use_container_width=True):
            if hash_pw(d0) != cfg["dashboard_pw_hash"]:
                st.error("Current password wrong.")
            elif not d1:
                st.error("Cannot be empty.")
            elif d1 != d2:
                st.error("Passwords don't match.")
            else:
                cfg["dashboard_pw_hash"] = hash_pw(d1)
                save_cfg(cfg)
                st.success("Updated.")
        st.markdown('<div class="sb-heading" style="margin-top:10px;">Upload Password</div>', unsafe_allow_html=True)
        u0 = st.text_input("Current", type="password", key="u0")
        u1 = st.text_input("New",     type="password", key="u1")
        u2 = st.text_input("Confirm", type="password", key="u2")
        if st.button("Update upload password", key="upd_u", use_container_width=True):
            if hash_pw(u0) != cfg["upload_pw_hash"]:
                st.error("Current password wrong.")
            elif not u1:
                st.error("Cannot be empty.")
            elif u1 != u2:
                st.error("Passwords don't match.")
            else:
                cfg["upload_pw_hash"] = hash_pw(u1)
                save_cfg(cfg)
                st.session_state.upload_auth = False
                st.success("Updated. Please re-authenticate.")

    if st.button("Sign Out", use_container_width=True):
        st.session_state.dashboard_auth = False
        st.session_state.upload_auth = False
        st.rerun()
    st.markdown('<div style="color:#3d5070;font-size:10px;text-align:center;padding-top:8px;">Iowa State Cyclones Athletics</div>', unsafe_allow_html=True)

# ── LOAD DATA + HEADER ────────────────────────────────────────────────────────
season = st.session_state.active_season
pdf = get_practice(season)
gdf = get_game(season)

st.markdown(f"""
<div class="isu-header">
  <div style="display:flex;align-items:center;gap:14px;">
    <div class="isu-logo-circle">ISU</div>
    <div class="isu-header-title">
      <h1>Iowa State Cyclones — Men's Basketball</h1>
      <p>Player Load Intelligence Dashboard</p>
    </div>
  </div>
  <div class="isu-header-right"><span>Season: {season}</span></div>
</div>
""", unsafe_allow_html=True)

if pdf is None and gdf is None:
    st.markdown("<br>", unsafe_allow_html=True)
    st.info(f"No data for **{season}** yet. Unlock uploads in the sidebar to get started.")
    st.stop()

# ── TEAM OVERVIEW ─────────────────────────────────────────────────────────────
if tab == "Team Overview":
    src = st.radio("Data source", ["Practice","Game"], horizontal=True)
    df = pdf if src=="Practice" else gdf
    if df is None:
        st.warning(f"No {src.lower()} data for {season} yet.")
        st.stop()

    sm = df.groupby("Player").agg(
        Sessions=("Player Load","count"),
        Avg_Load=("Player Load","mean"),
        Avg_Load_Per_Min=("Player Load Per Minute","mean"),
        Avg_Exp_Ratio=("Exp Ratio","mean"),
        Avg_Explosive=("Explosive Efforts","mean"),
        Avg_Jumps=("Total Jumps","mean"),
        Avg_Distance=("Estimated Distance","mean"),
    ).round(2).reset_index().sort_values("Avg_Load", ascending=False)

    top = sm.loc[sm["Avg_Load"].idxmax(),"Player"]
    st.markdown(f"""
    <div class="kpi-row">
      <div class="kpi-card"><div class="kpi-label">Roster Size</div><div class="kpi-value">{len(sm)}</div><div class="kpi-sub">Athletes tracked</div></div>
      <div class="kpi-card gold"><div class="kpi-label">Avg Team Load</div><div class="kpi-value">{sm["Avg_Load"].mean():.0f}</div><div class="kpi-sub">Per session</div></div>
      <div class="kpi-card"><div class="kpi-label">Top Load</div><div class="kpi-value">{sm["Avg_Load"].max():.0f}</div><div class="kpi-sub">{top.split()[-1]}</div></div>
      <div class="kpi-card gold"><div class="kpi-label">Avg Explosive</div><div class="kpi-value">{sm["Avg_Explosive"].mean():.0f}</div><div class="kpi-sub">Efforts per session</div></div>
      <div class="kpi-card"><div class="kpi-label">Avg Load / Min</div><div class="kpi-value">{sm["Avg_Load_Per_Min"].mean():.2f}</div><div class="kpi-sub">Intensity index</div></div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([2,1])
    with col1:
        st.markdown('<div class="chart-box"><h3>Average Player Load by Athlete</h3>', unsafe_allow_html=True)
        ss = sm.sort_values("Avg_Load", ascending=True)
        fig = go.Figure(go.Bar(
            x=ss["Avg_Load"], y=ss["Player"], orientation="h",
            marker_color=[GOLD if i==len(ss)-1 else CARDINAL for i in range(len(ss))],
            text=ss["Avg_Load"].apply(lambda v: f"{v:.0f}"),
            textposition="outside",
            textfont=dict(color="#94a3b8", size=11)))
        fig.update_layout(height=max(300,len(ss)*34), xaxis_title="Avg Player Load", **theme())
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="chart-box"><h3>Load/Min vs Explosive Efforts</h3>', unsafe_allow_html=True)
        fig2 = go.Figure(go.Scatter(
            x=sm["Avg_Load_Per_Min"], y=sm["Avg_Explosive"],
            mode="markers+text",
            text=sm["Player"].apply(lambda p: p.split()[-1]),
            textposition="top center",
            textfont=dict(color="#94a3b8", size=10),
            marker=dict(size=10, color=CARDINAL, line=dict(width=1, color="rgba(200,16,46,0.4)"))))
        fig2.update_layout(height=380, xaxis_title="Load/Min", yaxis_title="Explosive Efforts", **theme())
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="chart-box"><h3>Multi-Metric Radar — Top 8 by Load</h3>', unsafe_allow_html=True)
    top8 = sm.nlargest(8,"Avg_Load")
    rm = ["Avg_Load","Avg_Load_Per_Min","Avg_Explosive","Avg_Jumps","Avg_Distance"]
    rl = ["Player Load","Load/Min","Explosive","Jumps","Distance"]
    fig3 = go.Figure()
    for i, row in top8.iterrows():
        mx = [sm[m].max() for m in rm]
        vals = [row[m]/mx[j]*100 if mx[j] else 0 for j,m in enumerate(rm)]
        idx = list(top8.index).index(i)
        fig3.add_trace(go.Scatterpolar(
            r=vals+[vals[0]], theta=rl+[rl[0]],
            name=row["Player"].split()[-1],
            line=dict(color=COLORS[idx%len(COLORS)], width=2),
            fill="toself", fillcolor=hex_to_rgba(COLORS[idx%len(COLORS)])))
    fig3.update_layout(height=420,
        polar=dict(bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, color="#3d5070", gridcolor="rgba(255,255,255,0.06)"),
            angularaxis=dict(color="#94a3b8", gridcolor="rgba(255,255,255,0.06)")),
        **theme())
    st.plotly_chart(fig3, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    if src=="Practice" and "Date" in df.columns and df["Date"].nunique()>1:
        st.markdown('<div class="chart-box"><h3>Team Load Trend Over Time</h3>', unsafe_allow_html=True)
        trend = df.groupby("Date")["Player Load"].mean().reset_index().sort_values("Date")
        fig4 = go.Figure(go.Scatter(
            x=trend["Date"], y=trend["Player Load"],
            mode="lines+markers",
            line=dict(color=GOLD, width=2.5),
            marker=dict(size=7, color=GOLD, line=dict(width=2, color=CARDINAL)),
            fill="tozeroy", fillcolor=hex_to_rgba(GOLD, 0.07)))
        fig4.update_layout(height=260, xaxis_title="Date", **theme())
        st.plotly_chart(fig4, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="chart-box"><h3>Full Roster Table</h3>', unsafe_allow_html=True)
    disp = sm.rename(columns={"Sessions":"Sessions","Avg_Load":"Avg Load","Avg_Load_Per_Min":"Load/Min",
        "Avg_Exp_Ratio":"Exp Ratio","Avg_Explosive":"Explosive Efforts","Avg_Jumps":"Total Jumps",
        "Avg_Distance":"Est. Distance (mi)"})
    st.dataframe(disp.style.background_gradient(subset=["Avg Load","Explosive Efforts"], cmap="Reds"),
                 use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── PLAYER SPOTLIGHT ──────────────────────────────────────────────────────────
elif tab == "Player Spotlight":
    players = sorted(set(
        (pdf["Player"].unique().tolist() if pdf is not None else []) +
        (gdf["Player"].unique().tolist() if gdf is not None else [])
    ))
    col1, col2 = st.columns([1,3])
    with col1:
        player = st.selectbox("Player", players)
        metric = st.selectbox("Metric", ["Player Load","Player Load Per Minute",
                              "Explosive Efforts","Total Jumps","Estimated Distance"])
        initials = "".join(n[0] for n in player.split()[:2]).upper()
        p_rows = g_rows = ""
        if pdf is not None and player in pdf["Player"].values:
            ps = pdf[pdf["Player"]==player]
            p_rows = f"""
            <div class="stat-row"><span class="slabel">Practice Sessions</span><span class="sval">{len(ps)}</span></div>
            <div class="stat-row"><span class="slabel">Avg Load</span><span class="sval">{ps["Player Load"].mean():.0f}</span></div>
            <div class="stat-row"><span class="slabel">Avg Explosive</span><span class="sval">{ps["Explosive Efforts"].mean():.0f}</span></div>
            <div class="stat-row"><span class="slabel">Avg Load / Min</span><span class="sval">{ps["Player Load Per Minute"].mean():.2f}</span></div>
            <div class="stat-row"><span class="slabel">Avg Distance (mi)</span><span class="sval">{ps["Estimated Distance"].mean():.2f}</span></div>
            """
        if gdf is not None and player in gdf["Player"].values:
            gs = gdf[gdf["Player"]==player]
            g_rows = f"""
            <div class="stat-row"><span class="slabel" style="color:#F1BE48;">Games Played</span><span class="sval">{len(gs)}</span></div>
            <div class="stat-row"><span class="slabel" style="color:#F1BE48;">Avg Game Load</span><span class="sval">{gs["Player Load"].mean():.0f}</span></div>
            <div class="stat-row"><span class="slabel" style="color:#F1BE48;">Peak Game Load</span><span class="sval">{gs["Player Load"].max():.0f}</span></div>
            """
        st.markdown(f"""
        <div class="player-card">
          <div class="player-card-header">
            <div class="player-avatar">{initials}</div>
            <h2>{player}</h2>
            <div style="font-size:11px;color:rgba(255,255,255,0.55);margin-top:4px;letter-spacing:1px;">{season}</div>
          </div>
          <div class="player-card-body">{p_rows}{g_rows}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        if pdf is not None and player in pdf["Player"].values:
            pt = pdf[pdf["Player"]==player].sort_values("Date").reset_index(drop=True)
            roll = pt[metric].rolling(5, min_periods=1).mean()
            xv = pt["Date"] if "Date" in pt.columns else pt.index
            st.markdown('<div class="chart-box"><h3>Practice Trend</h3>', unsafe_allow_html=True)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=xv, y=pt[metric], name=metric,
                mode="lines+markers", line=dict(color=CARDINAL, width=1.5),
                marker=dict(size=5), opacity=0.75))
            fig.add_trace(go.Scatter(x=xv, y=roll, name="5-Session Rolling Avg",
                mode="lines", line=dict(color=GOLD, width=2.5)))
            fig.add_hline(y=pt[metric].mean(),
                line=dict(color="rgba(255,255,255,0.25)", width=1, dash="dot"),
                annotation_text="Season Avg", annotation_font_color="#94a3b8",
                annotation_font_size=10)
            fig.update_layout(height=280, **theme())
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        if gdf is not None and player in gdf["Player"].values:
            gp = gdf[gdf["Player"]==player].sort_values("Date")
            mv = gp[metric].mean()
            xc = gp["Opponent"] if "Opponent" in gp.columns else gp["Date"]
            st.markdown('<div class="chart-box"><h3>Game Performance</h3>', unsafe_allow_html=True)
            fig2 = go.Figure(go.Bar(
                x=xc, y=gp[metric],
                marker_color=[GOLD if v>=mv else "rgba(200,16,46,0.7)" for v in gp[metric]],
                text=gp[metric].apply(lambda v: f"{v:.0f}"),
                textposition="outside",
                textfont=dict(size=10, color="#94a3b8")))
            fig2.add_hline(y=mv, line=dict(color=GOLD, width=1.5, dash="dash"),
                annotation_text=f"Avg {mv:.0f}", annotation_font_color=GOLD,
                annotation_font_size=10)
            fig2.update_layout(xaxis_tickangle=-45, height=300, **theme())
            st.plotly_chart(fig2, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

# ── COMPARE PLAYERS ───────────────────────────────────────────────────────────
elif tab == "Compare Players":
    all_players = sorted(set(
        (pdf["Player"].unique().tolist() if pdf is not None else []) +
        (gdf["Player"].unique().tolist() if gdf is not None else [])
    ))
    c1,c2,c3,c4 = st.columns(4)
    with c1: pa = st.selectbox("Player A", all_players, index=0)
    with c2: pb = st.selectbox("Player B", all_players, index=min(1,len(all_players)-1))
    with c3: src = st.selectbox("Data", ["Practice","Game"])
    with c4: metric = st.selectbox("Metric", ["Player Load","Player Load Per Minute",
                                               "Explosive Efforts","Total Jumps","Estimated Distance"])
    df = pdf if src=="Practice" else gdf
    if df is None:
        st.warning(f"No {src.lower()} data uploaded.")
        st.stop()

    da = df[df["Player"]==pa].sort_values("Date").reset_index(drop=True) if "Date" in df.columns else df[df["Player"]==pa].reset_index(drop=True)
    db = df[df["Player"]==pb].sort_values("Date").reset_index(drop=True) if "Date" in df.columns else df[df["Player"]==pb].reset_index(drop=True)

    col1, col2 = st.columns([3,2])
    with col1:
        st.markdown('<div class="chart-box"><h3>Head-to-Head Trend</h3>', unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Scatter(y=da[metric], name=pa.split()[-1],
            line=dict(color=CARDINAL, width=2), mode="lines+markers", marker=dict(size=5)))
        fig.add_trace(go.Scatter(y=db[metric], name=pb.split()[-1],
            line=dict(color=GOLD, width=2), mode="lines+markers", marker=dict(size=5)))
        fig.update_layout(xaxis_title="Session", height=320, **theme())
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        if pdf is not None:
            rm = ["Player Load","Player Load Per Minute","Explosive Efforts","Total Jumps","Estimated Distance","Exp Ratio"]
            rl = ["Load","Load/Min","Explosive","Jumps","Distance","Exp Ratio"]
            rma = [c for c in rm if c in pdf.columns]
            rla = [rl[rm.index(c)] for c in rma]
            psa = pdf[pdf["Player"]==pa][rma].mean()
            psb = pdf[pdf["Player"]==pb][rma].mean()
            mx = pd.concat([psa,psb], axis=1).max(axis=1)
            nA = [(v/m*100 if m else 0) for v,m in zip(psa,mx)]
            nB = [(v/m*100 if m else 0) for v,m in zip(psb,mx)]
            st.markdown('<div class="chart-box"><h3>Radar Comparison</h3>', unsafe_allow_html=True)
            fig2 = go.Figure()
            for vals,name,color in [(nA,pa.split()[-1],CARDINAL),(nB,pb.split()[-1],GOLD)]:
                fig2.add_trace(go.Scatterpolar(
                    r=vals+[vals[0]], theta=rla+[rla[0]], name=name,
                    line=dict(color=color, width=2),
                    fill="toself", fillcolor=hex_to_rgba(color, 0.2)))
            fig2.update_layout(height=320,
                polar=dict(bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(visible=True, color="#3d5070", gridcolor="rgba(255,255,255,0.06)"),
                    angularaxis=dict(color="#94a3b8", gridcolor="rgba(255,255,255,0.06)")),
                **theme())
            st.plotly_chart(fig2, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

    col3,col4 = st.columns(2)
    with col3:
        st.markdown(f'<div class="chart-box"><h3>{pa.split()[-1]} Distribution</h3>', unsafe_allow_html=True)
        fig3 = go.Figure(go.Histogram(x=da[metric], nbinsx=min(12,max(3,len(da)//2)),
            marker_color=CARDINAL, opacity=0.85))
        fig3.update_layout(height=240, showlegend=False, **theme())
        st.plotly_chart(fig3, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="chart-box"><h3>{pb.split()[-1]} Distribution</h3>', unsafe_allow_html=True)
        fig4 = go.Figure(go.Histogram(x=db[metric], nbinsx=min(12,max(3,len(db)//2)),
            marker_color=GOLD, opacity=0.85))
        fig4.update_layout(height=240, showlegend=False, **theme())
        st.plotly_chart(fig4, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="chart-box"><h3>Side-by-Side Averages</h3>', unsafe_allow_html=True)
    if pdf is not None:
        rows = []
        for m in ["Player Load","Player Load Per Minute","Exp Ratio","Explosive Efforts","Total Jumps","Estimated Distance"]:
            if m not in pdf.columns:
                continue
            va = pdf[pdf["Player"]==pa][m].mean()
            vb = pdf[pdf["Player"]==pb][m].mean()
            rows.append({"Metric":m, pa.split()[-1]:f"{va:.2f}", pb.split()[-1]:f"{vb:.2f}",
                         "Edge": pa.split()[-1] if va>vb else pb.split()[-1]})
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── GAME ANALYSIS ─────────────────────────────────────────────────────────────
elif tab == "Game Analysis":
    if gdf is None:
        st.warning(f"No game data for {season} yet.")
        st.stop()
    players = sorted(gdf["Player"].unique())
    c1,c2 = st.columns(2)
    with c1: player = st.selectbox("Player", players)
    with c2: metric = st.selectbox("Metric", ["Player Load","Player Load Per Minute",
                                               "Explosive Efforts","Total Jumps","Estimated Distance"])
    gp = gdf[gdf["Player"]==player].sort_values("Date").reset_index(drop=True) if "Date" in gdf.columns else gdf[gdf["Player"]==player].reset_index(drop=True)
    mv = gp[metric].mean()
    pk = gp[metric].idxmax()
    pl = gp.loc[pk,"Opponent"] if "Opponent" in gp.columns else (gp.loc[pk,"Date"] if "Date" in gp.columns else "")

    st.markdown(f"""
    <div class="kpi-row">
      <div class="kpi-card"><div class="kpi-label">Games Played</div><div class="kpi-value">{len(gp)}</div><div class="kpi-sub">{player.split()[-1]}</div></div>
      <div class="kpi-card gold"><div class="kpi-label">Avg {metric}</div><div class="kpi-value">{mv:.1f}</div><div class="kpi-sub">Per game</div></div>
      <div class="kpi-card"><div class="kpi-label">Peak</div><div class="kpi-value">{gp[metric].max():.1f}</div><div class="kpi-sub">vs {pl}</div></div>
      <div class="kpi-card gold"><div class="kpi-label">Above-Avg Games</div><div class="kpi-value">{(gp[metric]>mv).sum()}</div><div class="kpi-sub">of {len(gp)} games</div></div>
    </div>
    """, unsafe_allow_html=True)

    xc = gp["Opponent"] if "Opponent" in gp.columns else (gp["Date"] if "Date" in gp.columns else gp.index)
    st.markdown('<div class="chart-box"><h3>Game-by-Game Performance</h3>', unsafe_allow_html=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=xc, y=gp[metric],
        marker_color=[CARDINAL if v>=mv else "rgba(200,16,46,0.35)" for v in gp[metric]],
        name=metric))
    fig.add_trace(go.Scatter(x=xc, y=[mv]*len(gp), mode="lines",
        line=dict(color=GOLD, width=2, dash="dash"), name=f"Avg {mv:.1f}"))
    fig.update_layout(xaxis_tickangle=-45, height=340, **theme())
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="chart-box"><h3>Full Game Log</h3>', unsafe_allow_html=True)
    sc = [c for c in ["Opponent","Date","Player Load","Player Load Per Minute","Exp Ratio",
                       "Explosive Efforts","Total Jumps","Estimated Distance"] if c in gp.columns]
    log = gp[sc].copy().round(2)
    st.dataframe(log.style.background_gradient(
        subset=[c for c in ["Player Load","Explosive Efforts"] if c in log.columns], cmap="Reds"),
        use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)
