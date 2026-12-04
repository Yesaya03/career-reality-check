"""Career Reality Check: dashboard mahasiswa (prototype inovasi BI untuk DICTIO Career Intelligence).
Seluruh data sintetis (fiktif). Jalankan:  streamlit run app.py
"""
from pathlib import Path
import pandas as pd
import altair as alt
import streamlit as st

HERE = Path(__file__).parent
FILES = ["mahasiswa", "dimensi", "tren", "skill", "prioritas", "pasar_bulanan", "jalur", "ringkasan_pasar"]
NAVY, BLUE, GREY, LGREY, GOLD = "#14213D", "#2F6FD6", "#6B7280", "#BFC5CE", "#C8943B"
GREEN, AMBER, RED, ORANGE = "#15803D", "#B45309", "#B91C1C", "#F59E0B"

st.set_page_config(page_title="Career Reality Check", layout="wide")


# ------------------------------------------------------------------ data
def find_csv(n):
    # cari di folder data/ dulu, lalu di folder yang sama dengan app.py
    for p in (HERE / "data" / f"{n}.csv", HERE / f"{n}.csv"):
        if p.exists():
            return p
    return None


missing = [f"{n}.csv" for n in FILES if find_csv(n) is None]
if missing:
    st.error("File data tidak ditemukan: " + ", ".join(missing)
             + ". Pastikan 8 file CSV ikut di-upload, di dalam folder `data/` "
               "atau di folder yang sama dengan app.py.")
    st.stop()


@st.cache_data
def load():
    d = {n: pd.read_csv(find_csv(n)) for n in FILES}
    d["tren"]["bulan"] = pd.to_datetime(d["tren"]["bulan"])
    d["pasar_bulanan"]["bulan"] = pd.to_datetime(d["pasar_bulanan"]["bulan"] + "-01")
    return d


D = load()
M = D["mahasiswa"].set_index("student_key")
J = D["jalur"].set_index("career_path")


def fmt(x, dec=1, sign=False, suffix=""):
    s = f"{x:+.{dec}f}" if sign else f"{x:.{dec}f}"
    return s.replace(".", ",") + suffix


# ------------------------------------------------------------------ style
st.markdown(f"""
<style>
.block-container {{padding-top: 1.6rem; max-width: 1250px;}}
h1, h2, h3 {{font-family: Cambria, Georgia, serif; color: {NAVY};}}
.band {{background:{NAVY}; color:white; padding:8px 14px; border-radius:6px; font-weight:600; margin:22px 0 12px 0;}}
.band span {{font-weight:400; opacity:.8;}}
.card {{background:#F3F4F6; border-radius:10px; padding:14px 16px; min-height:138px;}}
.card .lbl {{font-size:12px; font-weight:700; color:{GREY}; letter-spacing:.04em; text-transform:uppercase;}}
.card .val {{font-family:Cambria, Georgia, serif; font-size:34px; font-weight:700; line-height:1.25; margin:2px 0;}}
.card .note {{font-size:13px; color:{GREY};}}
.narasi {{background:#EEF3FC; border-radius:8px; padding:10px 14px; color:{NAVY}; font-style:italic; margin-top:10px;}}
.narasi.warn {{background:#FDF3E3; border-left:0;}}
.aksi {{display:flex; align-items:center; gap:14px; padding:10px 4px; border-bottom:1px solid #E5E7EB;}}
.aksi .no {{width:30px; height:30px; border-radius:50%; background:{GOLD}; color:white; display:flex; align-items:center; justify-content:center; font-weight:700;}}
.aksi .txt {{flex:1; font-size:16px; color:{NAVY};}}
.aksi .bar {{width:220px; background:#E5E7EB; border-radius:4px; height:12px; position:relative;}}
.aksi .bar div {{background:{BLUE}; height:12px; border-radius:4px;}}
.aksi .pp {{width:90px; text-align:right; font-weight:700;}}
.aksi .after {{width:120px; text-align:right; color:{GREY};}}
.small {{font-size:12px; color:{GREY};}}
</style>""", unsafe_allow_html=True)


def card(col, label, value, note, color=NAVY):
    col.markdown(f'<div class="card"><div class="lbl">{label}</div><div class="val" style="color:{color}">{value}</div>'
                 f'<div class="note">{note}</div></div>', unsafe_allow_html=True)


def band(title, sub):
    st.markdown(f'<div class="band">{title} &nbsp;|&nbsp; <span>{sub}</span></div>', unsafe_allow_html=True)


def axis_cfg(ch):
    return ch.configure_axis(labelFont="Calibri", titleFont="Calibri", labelColor="#4B5563", titleColor=GREY, gridColor="#EEF0F3",
                             labelFontSize=12, titleFontSize=12).configure_legend(labelFont="Calibri", titleFont="Calibri", orient="top",
                             labelFontSize=12, title=None).configure_view(strokeWidth=0).configure_title(font="Calibri", fontSize=15, color=NAVY, anchor="start")


# ------------------------------------------------------------------ sidebar
students = M.index.tolist()
with st.sidebar:
    st.markdown(f"### Career Reality Check")
    st.caption("Prototype inovasi BI untuk DICTIO Career Intelligence")
    qs = st.query_params.get("sid", "STU00082")
    sid = st.selectbox("Pilih mahasiswa", students, index=students.index(qs) if qs in students else students.index("STU00082"),
                       help="Ketik ID mahasiswa untuk mencari.")

s = M.loc[sid]
goal = s.career_goal
paths = J.index.tolist()
RP = D["ringkasan_pasar"].set_index("career_path")
same = RP[(RP.kelompok == RP.loc[goal, "kelompok"]) & (RP.index != goal)]
default_alt = same["rasio peminat"].idxmin() if len(same) else ("Backend Developer" if goal != "Backend Developer" else "Data Analyst")
if st.session_state.get("alt_for") != sid:          # mahasiswa berganti -> pakai default baru
    st.session_state["alt_for"] = sid
    st.session_state["alt_path"] = default_alt
alt_path = st.session_state["alt_path"]

st.title("Career Reality Check: Dashboard Mahasiswa")
sem = f"semester {int(s.semester)}" if pd.notna(s.semester) else ""
st.markdown(f"**{sid}** &nbsp;·&nbsp; goal **{goal}** &nbsp;·&nbsp; {s.prodi} &nbsp;·&nbsp; {sem} &nbsp;·&nbsp; {s.universitas}")

tab1, tab2, tab3 = st.tabs(["Dashboard mahasiswa", "Ringkasan pasar", "Panduan"])

# ================================================================== TAB 1
with tab1:
    # ---------- 1. POSISIKU
    band("1. POSISIKU", "seberapa siap aku, dan seberapa besar peluangku?")
    k3 = s["K3 peluang kerja 6 bln (%)"]
    k3c = GREEN if k3 >= 70 else (AMBER if k3 >= 40 else RED)
    c = st.columns(4)
    card(c[0], "Peluang kerja ≤ 6 bulan (K3)", fmt(k3, 0, suffix="%"), f"{s['K3 status']}: estimasi jika lulus dengan profil saat ini", k3c)
    card(c[1], "Career Readiness (K1)", fmt(s["K1 readiness"]), f"Tahap {s.stage}, tren 90 hari {fmt(s['tren 90 hari'], sign=True)}")
    k2 = s["K2 jarak ke benchmark"]
    card(c[2], "Jarak ke benchmark (K2)", fmt(k2, sign=True), "Sudah setara alumni berhasil" if k2 >= 0 else "Poin yang masih kurang", GREEN if k2 >= 0 else RED)
    card(c[3], "Benchmark alumni", fmt(s["benchmark alumni"]), s["sumber benchmark"])
    warn = s["K6 rasio peminat"] > 1.5
    import re
    narasi = re.sub(r"(\d+)\.(\d+)x", r"\1,\2×", s.narasi)
    st.markdown(f'<div class="narasi {"warn" if warn else ""}">{narasi}</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    dm = D["dimensi"][D["dimensi"].student_key == sid]
    ch = alt.Chart(dm, title="Dimensi kamu vs alumni yang berhasil").mark_bar(cornerRadiusEnd=3, height=11).encode(
        y=alt.Y("dimensi:N", sort=alt.EncodingSortField("urutan"), title=None, axis=alt.Axis(labelOverlap=False)),
        x=alt.X("nilai:Q", scale=alt.Scale(domain=[0, 100]), title="Skor (0–100)"),
        yOffset=alt.YOffset("seri:N", sort=["Kamu", "Alumni berhasil"]),
        color=alt.Color("seri:N", scale=alt.Scale(domain=["Kamu", "Alumni berhasil"], range=[BLUE, LGREY])),
        tooltip=["dimensi", "seri", alt.Tooltip("nilai:Q", format=".1f")]).properties(height=300)
    c1.altair_chart(axis_cfg(ch), width="stretch")
    tr = D["tren"][D["tren"].student_key == sid]
    ch = alt.Chart(tr, title="Tren readiness 12 bulan vs benchmark").mark_line(strokeWidth=2.5, point=True).encode(
        x=alt.X("bulan:T", title=None, axis=alt.Axis(format="%b %y")),
        y=alt.Y("nilai:Q", scale=alt.Scale(domain=[0, 100]), title="Skor"),
        color=alt.Color("seri:N", scale=alt.Scale(domain=["Readiness kamu", "Benchmark alumni"], range=[BLUE, "#9CA3AF"]), legend=alt.Legend(orient="top", title=None)),
        strokeDash=alt.StrokeDash("seri:N", scale=alt.Scale(domain=["Readiness kamu", "Benchmark alumni"], range=[[1, 0], [6, 4]]), legend=None),
        tooltip=[alt.Tooltip("bulan:T", format="%b %Y"), "seri", alt.Tooltip("nilai:Q", format=".1f")]).properties(height=300)
    c2.altair_chart(axis_cfg(ch), width="stretch")

    # ---------- 2. PASAR
    band("2. PASAR UNTUK GOAL-KU", "apakah goal-ku dicari, dan skill apa yang diminta?")
    c = st.columns(5)
    card(c[0], "Lowongan / bulan (K4)", fmt(s["K4 lowongan per bulan"], 0), f"Goal: {goal}")
    k5 = s["K5 tren permintaan (%)"]
    card(c[1], "Tren permintaan (K5)", fmt(k5, 0, sign=True, suffix="%"), f"{s['K5 status']}: 3 bln terakhir vs 3 bln pertama", GREEN if k5 > 10 else (RED if k5 < -10 else NAVY))
    k6 = s["K6 rasio peminat"]
    card(c[2], "Rasio peminat (K6)", fmt(k6, 2, suffix="×"), s["K6 status"], RED if k6 > 1.5 else (GREEN if k6 < 0.7 else NAVY))
    card(c[3], "Gaji entry (K10)", fmt(s["K10 gaji entry (juta)"], suffix=" jt"), "Median entry level; 55,6% lowongan cantumkan gaji")
    card(c[4], "Skill coverage (K7)", fmt(s["K7 skill coverage (%)"], 0, suffix="%"), f"Alumni berhasil: {fmt(s['coverage alumni berhasil (%)'], 0, suffix='%')}")

    c1, c2 = st.columns(2)
    sk = D["skill"][D["skill"].student_key == sid].sort_values("rank")
    ch = alt.Chart(sk, title="Skill paling dicari untuk goal-mu (% lowongan)").mark_bar(cornerRadiusEnd=3, height=16).encode(
        y=alt.Y("skill:N", sort=alt.EncodingSortField("rank"), title=None, axis=alt.Axis(labelOverlap=False, labelLimit=160)),
        x=alt.X("K8 % lowongan:Q", scale=alt.Scale(domain=[0, 100]), title="% lowongan yang meminta"),
        color=alt.Color("status (warna):N", scale=alt.Scale(domain=["Sudah dimiliki", "Belum dimiliki"], range=[BLUE, ORANGE])),
        tooltip=["skill", alt.Tooltip("K8 % lowongan:Q", format=".1f"), "label roadmap", "status detail"]).properties(height=300)
    c1.altair_chart(axis_cfg(ch), width="stretch")
    pb = D["pasar_bulanan"]
    pb = pb[pb.career_path.isin([goal, alt_path])].copy()
    pb["jalur"] = pb.career_path.where(pb.career_path != goal, goal + " (goal-ku)")
    dom = [goal + " (goal-ku)"] + ([alt_path] if alt_path != goal else [])
    ch = alt.Chart(pb, title=f"Lowongan per bulan: goal-mu vs {alt_path}").mark_line(strokeWidth=2.5, point=True).encode(
        x=alt.X("bulan:T", title=None, axis=alt.Axis(format="%b %y")), y=alt.Y("n_lowongan:Q", title="Lowongan", scale=alt.Scale(zero=True)),
        color=alt.Color("jalur:N", scale=alt.Scale(domain=dom, range=[BLUE, "#9CA3AF"][:len(dom)])),
        tooltip=["jalur", alt.Tooltip("bulan:T", format="%b %Y"), "n_lowongan"]).properties(height=300)
    c2.altair_chart(axis_cfg(ch), width="stretch")

    tbl = sk[["rank", "skill", "K8 % lowongan", "label roadmap", "status detail", "catatan"]].rename(
        columns={"rank": "#", "skill": "Skill", "K8 % lowongan": "% lowongan (K8)", "label roadmap": "Label Roadmap", "status detail": "Status kamu", "catatan": "Catatan"})
    tbl["Catatan"] = tbl["Catatan"].fillna("")

    def hl(row):
        out = [""] * len(row)
        if row["Status kamu"] == "Belum": out[4] = f"color:{AMBER}; font-weight:700"
        if row["Catatan"]: out[5] = f"color:{RED}; font-weight:700"
        return out
    st.dataframe(tbl.style.apply(hl, axis=1).format({"% lowongan (K8)": lambda v: fmt(v, 0, suffix="%")}), hide_index=True, width="stretch")

    # ---------- 3. PRIORITASKU
    band("3. PRIORITASKU", "langkah paling berdampak berikutnya (Smart Priority)")
    pr = D["prioritas"][D["prioritas"].student_key == sid].sort_values("rank")
    mx = max(pr["K9 tambahan peluang (pp)"].max(), 1)
    rows = ""
    for r in pr.itertuples():
        txt = r.aksi.split(". ", 1)[-1]
        w = r._4 / mx * 100
        rows += (f'<div class="aksi"><div class="no">{r.rank}</div><div class="txt" style="font-weight:{700 if r.rank == 1 else 400}">{txt}</div>'
                 f'<div class="bar"><div style="width:{w:.0f}%"></div></div><div class="pp">{fmt(r._4, sign=True)} pp</div>'
                 f'<div class="after">peluang → {fmt(r._5, 0, suffix="%")}</div></div>')
    st.markdown(rows, unsafe_allow_html=True)
    st.markdown('<p class="small">Tambahan peluang adalah estimasi model jika aksi dilakukan satu per satu (pp = poin persen). '
                'Urutan ini berbeda dari Prioritas Tindakan DICTIO saat ini pada 35% mahasiswa. Estimasi, bukan jaminan.</p>', unsafe_allow_html=True)

    # ---------- 4. BANDINGKAN
    band("4. BANDINGKAN JALUR", "kalau pasar goal-ku sempit, jalur mana yang bisa jadi alternatif?")
    st.selectbox("Bandingkan goal-ku dengan jalur:", [p for p in paths if p != goal], key="alt_path",
                 help="Otomatis terisi jalur lain di kelompok yang sama dengan persaingan paling rendah. Bisa diganti.")
    fm = {"Lowongan per bulan": lambda v: fmt(v, 0), "Tren permintaan (%)": lambda v: fmt(v, 0, sign=True, suffix="%"),
          "Rasio peminat": lambda v: fmt(v, 2, suffix="×"), "Gaji entry (juta)": lambda v: fmt(v, suffix=" jt"),
          "Alumni kerja <= 6 bln (%)": lambda v: fmt(v, 0, suffix="%"), "Alumni belum bekerja (%)": lambda v: fmt(v, 0, suffix="%"),
          "Alumni sesuai goal (%)": lambda v: fmt(v, 0, suffix="%"), "Benchmark readiness": lambda v: fmt(v),
          "Jumlah alumni responden": lambda v: fmt(v, 0)}
    label = {"Lowongan per bulan": "Lowongan per bulan (K4)", "Tren permintaan (%)": "Tren permintaan (K5)", "Rasio peminat": "Rasio peminat per lowongan (K6)",
             "Gaji entry (juta)": "Median gaji entry (K10)", "Alumni kerja <= 6 bln (%)": "Alumni bekerja ≤ 6 bulan (K11)", "Alumni belum bekerja (%)": "Alumni belum bekerja",
             "Alumni sesuai goal (%)": "Alumni bekerja sesuai goal", "Benchmark readiness": "Benchmark readiness alumni berhasil", "Jumlah alumni responden": "Jumlah alumni responden"}
    comp = pd.DataFrame({"Indikator": [label[k] for k in fm], f"{goal} (goal-ku)": [fm[k](J.loc[goal, k]) for k in fm],
                         f"{alt_path} (alternatif)": [fm[k](J.loc[alt_path, k]) for k in fm]})
    st.dataframe(comp, hide_index=True, width="stretch")
    st.markdown('<p class="small">Indikator alumni untuk jalur dengan kurang dari 10 responden sebaiknya dibaca hati-hati.</p>', unsafe_allow_html=True)

# ================================================================== TAB 2
with tab2:
    st.subheader("Minat mahasiswa vs permintaan lowongan (16 jalur)")
    rp = D["ringkasan_pasar"].copy()
    rp = rp.sort_values("rasio peminat", ascending=False)
    rp["kategori"] = rp["rasio peminat"].apply(lambda r: "Peminat > 1,5× porsi lowongan" if r > 1.5 else "Lainnya")
    order = rp.career_path.tolist()
    base = alt.Chart(rp).encode(y=alt.Y("career_path:N", sort=order, title=None, axis=alt.Axis(labelLimit=220, labelOverlap=False)))
    rule = base.mark_rule(strokeWidth=2.5, opacity=0.5).encode(x=alt.X("% lowongan:Q", title="% (porsi)"), x2="% mahasiswa aktif:Q",
                                                                color=alt.Color("kategori:N", scale=alt.Scale(domain=["Peminat > 1,5× porsi lowongan", "Lainnya"], range=[BLUE, LGREY]), legend=None))
    p1 = base.mark_point(size=90, filled=False, strokeWidth=2, color="#9CA3AF").encode(x="% lowongan:Q", tooltip=["career_path", "% lowongan"])
    p2 = base.mark_circle(size=110).encode(x="% mahasiswa aktif:Q", color=alt.Color("kategori:N", scale=alt.Scale(domain=["Peminat > 1,5× porsi lowongan", "Lainnya"], range=[BLUE, "#9CA3AF"])),
                                           tooltip=["career_path", "% mahasiswa aktif", "rasio peminat"])
    st.altair_chart(axis_cfg((rule + p1 + p2).properties(height=480, title="Lingkaran kosong = % lowongan · titik = % mahasiswa aktif")), width="stretch")

    show = rp[["career_path", "% mahasiswa aktif", "% lowongan", "rasio peminat", "lowongan per bulan", "tren (%)", "gaji entry (juta)", "alumni kerja <= 6 bln (%)"]]

    def hl2(v):
        return f"color:{RED}; font-weight:700; background:#FEE2E2" if v > 1.5 else (f"color:{GREEN}; font-weight:700; background:#DCFCE7" if v < 0.7 else "")
    show = show.rename(columns={"career_path": "Jalur karier"})
    st.dataframe(show.style.map(hl2, subset=["rasio peminat"]).format({"% mahasiswa aktif": "{:.1f}%", "% lowongan": "{:.1f}%", "rasio peminat": "{:.2f}×",
                 "lowongan per bulan": "{:.0f}", "tren (%)": "{:+.0f}%", "gaji entry (juta)": "{:.1f}", "alumni kerja <= 6 bln (%)": "{:.0f}%"}, decimal=","),
                 hide_index=True, width="stretch", height=36 * 17 + 4)

# ================================================================== TAB 3
with tab3:
    st.subheader("Cara memakai")
    st.markdown("1. Pilih mahasiswa di panel kiri (ketik ID untuk mencari). Jalur alternatif dipilih di bagian Bandingkan jalur.\n2. Baca dari atas ke bawah: Posisiku → Pasar → Prioritasku → Bandingkan jalur.\n"
                "3. Arahkan kursor ke grafik untuk melihat detail angka.")
    st.subheader("Definisi indikator")
    kpi = pd.DataFrame([
        ("K1", "Career Readiness", "0,30·D1 + 0,25·D2 + 0,20·D3 + 0,10·D4 + 0,10·D5 + 0,05·D6 (skala 0–100)"),
        ("K2", "Jarak ke benchmark", "K1 dikurangi median readiness saat lulus alumni yang bekerja ≤ 3 bulan dan sesuai goal (58,5 jika data jalur < 10)"),
        ("K3", "Peluang kerja ≤ 6 bulan", "Estimasi regresi logistik (D1–D6 + permintaan jalur). ≥ 70% baik; 40–69% perlu ditingkatkan; < 40% perlu perhatian"),
        ("K4", "Lowongan per bulan", "Lowongan unik Des 2025–Nov 2026 setelah deduplikasi, dibagi 12"),
        ("K5", "Tren permintaan", "Lowongan 3 bulan terakhir vs 3 bulan pertama. > +10% tumbuh; < −10% menurun"),
        ("K6", "Rasio peminat", "% mahasiswa aktif yang memilih jalur ÷ % lowongan jalur. > 1,5 persaingan ketat; < 0,7 peluang terbuka"),
        ("K7", "Skill coverage", "Seberapa besar skill mahasiswa menutupi skill yang diminta lowongan goal-nya (verified = 1, self-claimed = 0,5)"),
        ("K8", "% lowongan per skill", "Persentase lowongan jalur yang meminta skill. ≥ 50% = skill inti pasar"),
        ("K9", "Tambahan peluang", "Kenaikan K3 menurut model jika satu aksi dilakukan (poin persen)"),
        ("K10", "Gaji entry", "Median titik tengah gaji lowongan entry level yang mencantumkan gaji"),
        ("K11", "Hasil kerja alumni", "Persentase alumni responden yang bekerja ≤ 6 bulan setelah lulus"),
    ], columns=["Kode", "Indikator", "Definisi"])
    st.dataframe(kpi, hide_index=True, width="stretch")
    st.info("Seluruh data sintetis (fiktif), dibangkitkan untuk project akhir. Angka bukan gambaran pasar kerja atau alumni sebenarnya.")
