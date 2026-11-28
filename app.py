"""
Dashboard BI — Customer Personality Analysis
PT Santapan Nusantara Retail (fiktif) · Modul 6 Skema Data Analyst

Sumber data : data_analitik.csv (keluaran Modul 5 notebook Analisis_Marketing_Campaign.ipynb)
Jalankan    : streamlit run app.py
"""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

st.set_page_config(page_title="Dashboard Customer Personality — PT Santapan Nusantara", page_icon="📊", layout="wide")

# ----------------------------------------------------------------------------
# Konstanta: palet (validated reference palette, slot berurutan, tidak diulang)
# ----------------------------------------------------------------------------
SLOT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SEGMENTS = ["S1 Premium Tanpa Anak", "S2 Premium Keluarga", "S3 Hemat Keluarga", "S4 Hemat Tanpa Anak"]
SEG_COLOR = dict(zip(SEGMENTS, SLOT[:4]))                     # warna mengikuti entitas, bukan peringkat
MNT = ["MntWines", "MntFruits", "MntMeatProducts", "MntFishProducts", "MntSweetProducts", "MntGoldProds"]
MNT_LABEL = {"MntWines": "Anggur", "MntFruits": "Buah", "MntMeatProducts": "Daging",
             "MntFishProducts": "Ikan", "MntSweetProducts": "Manisan", "MntGoldProds": "Gold"}
PROD_COLOR = dict(zip(MNT_LABEL.values(), SLOT))
CH = ["NumWebPurchases", "NumCatalogPurchases", "NumStorePurchases"]
CH_LABEL = {"NumWebPurchases": "Web", "NumCatalogPurchases": "Katalog", "NumStorePurchases": "Toko"}
CH_COLOR = dict(zip(CH_LABEL.values(), SLOT[:3]))
PARENT_COLOR = {"Tanpa anak": SLOT[0], "Punya anak": SLOT[1]}
CMP = ["AcceptedCmp1", "AcceptedCmp2", "AcceptedCmp3", "AcceptedCmp4", "AcceptedCmp5", "Response"]


def gaya(fig, h=360, legend=True):
    """Gaya grafik seragam: latar putih, grid tipis, teks netral, tanpa sumbu ganda."""
    fig.update_layout(
        template="plotly_white", height=h, margin=dict(l=10, r=10, t=50, b=10),
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif", color=INK, size=13),
        title_font=dict(size=15, color=INK), showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None, font=dict(color=INK2)),
        barcornerradius=4, bargap=0.25, hoverlabel=dict(bgcolor="white", font_color=INK),
    )
    fig.update_xaxes(gridcolor=GRID, linecolor=AXIS, tickfont=dict(color=INK2), title_font=dict(color=INK2))
    fig.update_yaxes(gridcolor=GRID, linecolor=AXIS, tickfont=dict(color=INK2), title_font=dict(color=INK2))
    return fig


def rp(x):
    return f"{x:,.0f}".replace(",", ".")


def fmt2(x):
    return f"{x:.2f}".replace(".", ",")


def pct(x, d=1):
    return f"{x * 100:.{d}f}%".replace(".", ",")


@st.cache_data
def load():
    df = pd.read_csv("data_analitik.csv", parse_dates=["Dt_Customer"])
    df["Age_Group"] = pd.Categorical(df.Age_Group, ["18–34", "35–44", "45–54", "55–64", "65+"], ordered=True)
    df["Income_Group"] = pd.Categorical(df.Income_Group, ["Q1 Rendah", "Q2", "Q3", "Q4 Tinggi"], ordered=True)
    df["Segment"] = pd.Categorical(df.Segment, SEGMENTS, ordered=True)
    return df


raw = load()

# ----------------------------------------------------------------------------
# Header & filter (satu baris, berlaku untuk seluruh tampilan)
# ----------------------------------------------------------------------------
st.title("Dashboard Customer Personality Analysis")
st.caption("PT Santapan Nusantara Retail (fiktif) · Basis pelanggan terdaftar Jul 2012 – Jun 2014 · "
           "Belanja = akumulasi 2 tahun terakhir (satuan moneter, SM) · Sumber: data_analitik.csv (hasil cleaning & segmentasi)")

f1, f2, f3, f4, f5 = st.columns([2.2, 1.3, 1.3, 1.3, 1.9])
seg_f = f1.multiselect("Segmen", SEGMENTS, default=SEGMENTS)
par_f = f2.multiselect("Status anak", ["Tanpa anak", "Punya anak"], default=["Tanpa anak", "Punya anak"])
liv_f = f3.multiselect("Status tinggal", ["Berpasangan", "Sendiri", "Unknown"], default=["Berpasangan", "Sendiri", "Unknown"])
edu_f = f4.multiselect("Pendidikan", ["Dasar", "Sarjana", "Pascasarjana"], default=["Dasar", "Sarjana", "Pascasarjana"])
inc_min, inc_max = int(raw.Income.min()), int(raw.Income.max())
inc_f = f5.slider("Rentang Income (SM)", inc_min, inc_max, (inc_min, inc_max), step=1000)

df = raw[raw.Segment.isin(seg_f) & raw.Is_Parent.isin(par_f) & raw.Living_With.isin(liv_f)
         & raw.Edu_Group.isin(edu_f) & raw.Income.between(*inc_f)]

if df.empty:
    st.warning("Tidak ada pelanggan yang cocok dengan filter. Longgarkan filter di atas.")
    st.stop()
st.caption(f"Menampilkan **{len(df):,}** dari {len(raw):,} pelanggan ({pct(len(df) / len(raw))}).".replace(",", "."))

# ----------------------------------------------------------------------------
# KPI
# ----------------------------------------------------------------------------
rr = df.Response.mean()
k = st.columns(6)
k[0].metric("Jumlah pelanggan", rp(len(df)))
k[1].metric("Total belanja (SM)", rp(df.MntTotal.sum()))
k[2].metric("Median belanja / pelanggan", rp(df.MntTotal.median()))
k[3].metric("Response rate kampanye terakhir", pct(rr),
            help="Persentase pelanggan yang menerima penawaran kampanye terakhir (Response = 1).")
k[4].metric("Pernah menerima kampanye 1–5", pct(df.Ever_Accepted.mean()))
k[5].metric("Rata-rata pembelian / pelanggan", f"{df.NumPurchases.mean():.1f}".replace(".", ","))

tab0, tab1, tab2, tab3, tab4 = st.tabs(["Ringkasan segmen", "People × Product", "Promotion", "Place", "Insight"])

# ----------------------------------------------------------------------------
# TAB 0 — Ringkasan segmen
# ----------------------------------------------------------------------------
with tab0:
    c1, c2 = st.columns([1.15, 1])
    seg = df.groupby("Segment", observed=True).agg(pelanggan=("ID", "size"), belanja=("MntTotal", "sum"))
    seg["% pelanggan"] = seg.pelanggan / seg.pelanggan.sum() * 100
    seg["% nilai belanja"] = seg.belanja / seg.belanja.sum() * 100
    long = seg[["% pelanggan", "% nilai belanja"]].reset_index().melt("Segment", var_name="ukuran", value_name="persen")
    fig = px.bar(long, x="persen", y="Segment", color="ukuran", barmode="group", orientation="h",
                 color_discrete_map={"% pelanggan": SLOT[0], "% nilai belanja": SLOT[1]},
                 text=long.persen.map(lambda v: f"{v:.0f}%"),
                 title="Siapa penyumbang nilai belanja? Porsi pelanggan vs porsi nilai belanja per segmen",
                 category_orders={"Segment": SEGMENTS})
    fig.update_traces(textposition="outside", cliponaxis=False, hovertemplate="<b>%{x:.1f}%</b><br>%{y}<extra></extra>")
    fig.update_yaxes(title=None); fig.update_xaxes(title="%", range=[0, max(60, long.persen.max() * 1.15)])
    c1.plotly_chart(gaya(fig, 380), width="stretch")

    prof = df.groupby("Segment", observed=True).agg(
        Pelanggan=("ID", "size"), Income_median=("Income", "median"), Belanja_median=("MntTotal", "median"),
        Porsi_diskon_median=("Deals_Share", "median"), Response_rate=("Response", "mean"))
    prof["Response_rate"] = (prof.Response_rate * 100).round(1)
    prof["Porsi_diskon_median"] = (prof.Porsi_diskon_median * 100).round(0)
    with c2:
        st.markdown("**Profil segmen** — aturan: belanja Premium jika MntTotal ≥ median (396), lalu dibagi punya/tanpa anak")
        prof[["Income_median", "Belanja_median"]] = prof[["Income_median", "Belanja_median"]].round(0).astype(int)
        st.dataframe(prof.round(1).rename(columns={"Income_median": "Income", "Belanja_median": "Belanja", "Porsi_diskon_median": "Diskon (%)", "Response_rate": "Response (%)"}),
                     width="stretch")
        st.markdown(
            "- **S1 Premium Tanpa Anak**: pendapatan tertinggi, paling responsif, banyak lewat katalog.\n"
            "- **S2 Premium Keluarga**: belanja besar, sangat didominasi anggur.\n"
            "- **S3 Hemat Keluarga**: kelompok terbesar, belanja kecil, paling banyak memakai diskon.\n"
            "- **S4 Hemat Tanpa Anak**: pendapatan terendah, porsi produk Gold tertinggi.")

# ----------------------------------------------------------------------------
# TAB 1 — People × Product
# ----------------------------------------------------------------------------
with tab1:
    c1, c2 = st.columns(2)
    sc = df
    rho = stats.spearmanr(sc.Income, sc.MntTotal).statistic if len(sc) > 2 else np.nan
    fig = px.scatter(sc, x="Income", y="MntTotal", color="Is_Parent", color_discrete_map=PARENT_COLOR, opacity=0.55,
                     category_orders={"Is_Parent": ["Tanpa anak", "Punya anak"]},
                     hover_data={"Segment": True, "Children": True, "Income": ":,.0f", "MntTotal": ":,.0f"},
                     title=f"Belanja naik seiring pendapatan (ρ Spearman = {fmt2(rho)}); pelanggan tanpa anak belanja lebih besar")
    fig.update_traces(marker=dict(size=8, line=dict(width=1, color="white")))
    fig.update_xaxes(title="Income (SM)"); fig.update_yaxes(title="Total belanja 2 tahun (SM)")
    c1.plotly_chart(gaya(fig, 400), width="stretch")

    by = c2.radio("Bandingkan median belanja menurut", ["Jumlah anak", "Kelompok usia", "Pendidikan", "Status tinggal", "Kuartil Income"],
                  horizontal=True)
    col = {"Jumlah anak": "Children", "Kelompok usia": "Age_Group", "Pendidikan": "Edu_Group",
           "Status tinggal": "Living_With", "Kuartil Income": "Income_Group"}[by]
    g = df.groupby(col, observed=True).agg(median=("MntTotal", "median"), n=("ID", "size")).reset_index()
    g[col] = g[col].astype(int).astype(str) if col == "Children" else g[col].astype(str)
    fig = px.bar(g, x=col, y="median", text=g["median"].map(rp), custom_data=["n"],
                 title=f"Median total belanja menurut {by.lower()}")
    fig.update_traces(marker_color=SLOT[0], textposition="outside", cliponaxis=False,
                      hovertemplate="<b>%{y:,.0f} SM</b><br>%{x} · n = %{customdata[0]}<extra></extra>")
    fig.update_xaxes(title=None, type="category"); fig.update_yaxes(title="Median MntTotal (SM)")
    c2.plotly_chart(gaya(fig, 360, legend=False), width="stretch")

    comp = df.groupby("Segment", observed=True)[MNT].sum()
    comp = (comp.div(comp.sum(axis=1), axis=0) * 100).rename(columns=MNT_LABEL).reset_index().melt("Segment", var_name="Produk", value_name="persen")
    fig = px.bar(comp, y="Segment", x="persen", color="Produk", orientation="h", color_discrete_map=PROD_COLOR,
                 text=comp.persen.map(lambda v: f"{v:.0f}%" if v >= 6 else ""), category_orders={"Segment": SEGMENTS, "Produk": list(MNT_LABEL.values())},
                 title="Produk dominan per segmen: anggur & daging menguasai semua segmen; S3 dan S4 relatif banyak membeli Gold")
    fig.update_traces(marker_line=dict(width=2, color="white"), insidetextfont=dict(color="white"),
                      hovertemplate="<b>%{x:.1f}%</b><br>%{fullData.name} · %{y}<extra></extra>")
    fig.update_yaxes(title=None); fig.update_xaxes(title="% dari nilai belanja segmen")
    st.plotly_chart(gaya(fig, 340), width="stretch")
    with st.expander("Tabel komposisi produk (%)"):
        st.dataframe(comp.pivot(index="Segment", columns="Produk", values="persen").round(1)[list(MNT_LABEL.values())], width="stretch")

# ----------------------------------------------------------------------------
# TAB 2 — Promotion
# ----------------------------------------------------------------------------
with tab2:
    avg = df.Response.mean()

    c1, c2 = st.columns(2)
    r = df.dropna(subset=["Response"]).groupby("Segment", observed=True).agg(rr=("Response", "mean"), n=("ID", "size")).reset_index()
    fig = px.bar(r, x="rr", y="Segment", orientation="h", text=r.rr.map(pct), custom_data=["n"],
                 color="Segment", color_discrete_map=SEG_COLOR, category_orders={"Segment": SEGMENTS},
                 title="Response rate kampanye terakhir per segmen: S1 paling responsif")
    fig.update_traces(textposition="outside", cliponaxis=False,
                      hovertemplate="<b>%{x:.1%}</b><br>%{y}<br>n = %{customdata[0]}<extra></extra>")
    fig.add_vline(x=avg, line_dash="dash", line_color=INK2, annotation_text=f"rata-rata {pct(avg)}",
                  annotation_position="top", annotation_font_color=INK2)
    fig.update_xaxes(tickformat=".0%", title="Response rate", range=[0, max(0.4, r.rr.max() * 1.25)]); fig.update_yaxes(title=None)
    c1.plotly_chart(gaya(fig, 360, legend=False), width="stretch")

    h = df.dropna(subset=["Response", "TotalAcceptedCmp"]).copy()
    h["Riwayat"] = h.TotalAcceptedCmp.clip(upper=3).astype(int).astype(str).replace({"3": "3+"})
    hr = h.groupby("Riwayat").agg(rr=("Response", "mean"), n=("ID", "size")).reset_index()
    fig = px.bar(hr, x="Riwayat", y="rr", text=hr.rr.map(pct), custom_data=["n"],
                 title="Pelanggan yang pernah menerima kampanye sebelumnya jauh lebih responsif")
    fig.update_traces(marker_color=SLOT[0], textposition="outside", cliponaxis=False,
                      hovertemplate="<b>%{y:.1%}</b><br>%{x} kampanye diterima · n = %{customdata[0]}<extra></extra>")
    fig.update_xaxes(title="Jumlah kampanye 1–5 yang pernah diterima", type="category")
    fig.update_yaxes(tickformat=".0%", title="Response rate", range=[0, 1])
    c2.plotly_chart(gaya(fig, 360, legend=False), width="stretch")

    c3, c4 = st.columns(2)
    rc = df.dropna(subset=["Response"]).copy()
    rc["Recency_grp"] = pd.cut(rc.Recency, [-1, 24, 49, 74, 99], labels=["0–24", "25–49", "50–74", "75–99"])
    rcy = rc.groupby("Recency_grp", observed=True).agg(rr=("Response", "mean"), n=("ID", "size")).reset_index()
    fig = px.bar(rcy, x="Recency_grp", y="rr", text=rcy.rr.map(pct), custom_data=["n"],
                 title="Makin baru belanja terakhir, makin responsif")
    fig.update_traces(marker_color=SLOT[0], textposition="outside", cliponaxis=False,
                      hovertemplate="<b>%{y:.1%}</b><br>Recency %{x} hari · n = %{customdata[0]}<extra></extra>")
    fig.update_xaxes(title="Hari sejak belanja terakhir", type="category"); fig.update_yaxes(tickformat=".0%", title="Response rate")
    c3.plotly_chart(gaya(fig, 340, legend=False), width="stretch")

    d = df.dropna(subset=["Deals_Share"]).groupby("Income_Group", observed=True).apply(
        lambda x: pd.Series({"Tanpa anak": x.loc[x.Children == 0, "Deals_Share"].median(),
                             "Punya anak": x.loc[x.Children > 0, "Deals_Share"].median()}), include_groups=False)
    d = d.reset_index().melt("Income_Group", var_name="Is_Parent", value_name="porsi")
    d["Income_Group"] = d.Income_Group.astype(str)
    fig = px.bar(d, x="Income_Group", y="porsi", color="Is_Parent", barmode="group", color_discrete_map=PARENT_COLOR,
                 text=d.porsi.map(lambda v: "" if pd.isna(v) else f"{v * 100:.0f}%"),
                 title="Pada pendapatan yang sama, keluarga beranak lebih banyak membeli saat diskon")
    fig.update_traces(textposition="outside", cliponaxis=False, hovertemplate="<b>%{y:.0%}</b><br>%{x}<extra></extra>")
    fig.update_xaxes(title="Kuartil Income", type="category"); fig.update_yaxes(tickformat=".0%", title="Median porsi pembelian diskon")
    c4.plotly_chart(gaya(fig, 340), width="stretch")

    acc = (df[CMP].mean() * 100).rename(lambda c: c.replace("AcceptedCmp", "Kampanye ").replace("Response", "Terakhir")).reset_index()
    acc.columns = ["Kampanye", "rate"]
    fig = px.bar(acc, x="Kampanye", y="rate", text=acc.rate.map(lambda v: f"{v:.1f}%".replace(".", ",")),
                 title="Tingkat penerimaan per kampanye: kampanye terakhir paling berhasil, kampanye 2 paling lemah")
    fig.update_traces(marker_color=SLOT[0], textposition="outside", cliponaxis=False, hovertemplate="<b>%{y:.1f}%</b><br>%{x}<extra></extra>")
    fig.update_xaxes(title=None, type="category"); fig.update_yaxes(title="% pelanggan menerima", range=[0, max(20, acc.rate.max() * 1.25)])
    st.plotly_chart(gaya(fig, 300, legend=False), width="stretch")

# ----------------------------------------------------------------------------
# TAB 3 — Place
# ----------------------------------------------------------------------------
with tab3:
    c1, c2 = st.columns(2)
    ch = df.groupby("Segment", observed=True)[CH].sum()
    ch = (ch.div(ch.sum(axis=1), axis=0) * 100).rename(columns=CH_LABEL).reset_index().melt("Segment", var_name="Kanal", value_name="persen")
    fig = px.bar(ch, y="Segment", x="persen", color="Kanal", orientation="h", color_discrete_map=CH_COLOR,
                 text=ch.persen.map(lambda v: f"{v:.0f}%"), category_orders={"Segment": SEGMENTS, "Kanal": list(CH_LABEL.values())},
                 title="Komposisi kanal pembelian per segmen: S1 paling banyak lewat katalog")
    fig.update_traces(marker_line=dict(width=2, color="white"), insidetextfont=dict(color="white"),
                      hovertemplate="<b>%{x:.1f}%</b><br>%{fullData.name} · %{y}<extra></extra>")
    fig.update_yaxes(title=None); fig.update_xaxes(title="% dari jumlah pembelian")
    c1.plotly_chart(gaya(fig, 360), width="stretch")

    a = df
    if len(a) > 10:
        rows = [{"Kelompok": "Semua pelanggan", "rho": stats.spearmanr(a.NumWebVisitsMonth, a.MntTotal).statistic}]
        for q, g in a.groupby("Income_Group", observed=True):
            if len(g) > 10:
                rows.append({"Kelompok": f"Income {q}", "rho": stats.spearmanr(g.NumWebVisitsMonth, g.MntTotal).statistic})
        cr = pd.DataFrame(rows)
        fig = px.bar(cr, y="Kelompok", x="rho", orientation="h", text=cr.rho.map(lambda v: f"{v:+.2f}".replace(".", ",")),
                     title="Kunjungan web vs belanja: negatif secara total, tetapi tidak negatif pada pendapatan yang sama")
        fig.update_traces(marker_color=[SLOT[1]] + [SLOT[0]] * (len(cr) - 1), textposition="outside", cliponaxis=False,
                          hovertemplate="<b>ρ = %{x:.2f}</b><br>%{y}<extra></extra>")
        fig.add_vline(x=0, line_color=AXIS)
        fig.update_xaxes(range=[-1, 1], title="ρ Spearman kunjungan web – total belanja"); fig.update_yaxes(title=None, autorange="reversed")
        c2.plotly_chart(gaya(fig, 360, legend=False), width="stretch")
        c2.caption("Pendapatan adalah confounder: pelanggan berpendapatan rendah lebih sering berkunjung ke web tetapi belanjanya kecil.")

    w = df[df.NumWebVisitsMonth <= 10].copy()
    w["Kunjungan"] = w.NumWebVisitsMonth.astype(int).astype(str)
    fig = px.box(w, x="Kunjungan", y="MntTotal", color="Is_Parent", color_discrete_map=PARENT_COLOR,
                 category_orders={"Kunjungan": [str(i) for i in range(11)], "Is_Parent": ["Tanpa anak", "Punya anak"]},
                 title="Kunjungan web per bulan vs total belanja: pengunjung web yang sering umumnya belanja lebih kecil")
    fig.update_xaxes(title="Kunjungan web bulan terakhir"); fig.update_yaxes(title="MntTotal (SM)")
    st.plotly_chart(gaya(fig, 360), width="stretch")
    st.caption("Kunjungan > 10/bulan (sangat jarang) tidak ditampilkan. Rata-rata pembelian per pelanggan: "
               + ", ".join(f"{CH_LABEL[c]} {df[c].mean():.1f}".replace(".", ",") for c in CH) + ".")

# ----------------------------------------------------------------------------
# TAB 4 — Insight & catatan (Modul 6b + keterlacakan 6e)
# ----------------------------------------------------------------------------
with tab4:
    st.subheader("3 insight utama")
    st.caption("Dihitung dari seluruh data (2.240 pelanggan), tidak terpengaruh filter.")
    A = raw; Ai = raw
    strat = A.pivot_table(index="Income_Group", columns="Is_Parent", values="MntTotal", aggfunc="median", observed=True)
    selisih = (strat["Tanpa anak"] / strat["Punya anak"] - 1) * 100
    rec = A[A.Recency <= 24].Response.mean()
    web_q = Ai.groupby("Income_Group", observed=True).apply(lambda g: stats.spearmanr(g.NumWebVisitsMonth, g.MntTotal).statistic, include_groups=False)
    ins = [
        ("1. Pendapatan dan jumlah anak menentukan nilai belanja (People → Product)",
         f"ρ Income–belanja = **{fmt2(stats.spearmanr(Ai.Income, Ai.MntTotal).statistic)}**; ρ anak–belanja = **{fmt2(stats.spearmanr(A.Children, A.MntTotal).statistic)}**. "
         f"Pada kelompok pendapatan (kuartil) yang sama, pelanggan tanpa anak tetap belanja **{selisih.min():.0f}–{selisih.max():.0f}% lebih besar**.",
         "Pendapatan adalah *confounder*: keluarga beranak rata-rata berpendapatan lebih rendah. Namun efek anak tetap terlihat walaupun pendapatannya setara.",
         "Data satu titik waktu; tidak membuktikan bahwa memiliki anak *menyebabkan* belanja turun."),
        ("2. Respons kampanye terkonsentrasi pada pelanggan tertentu (Promotion)",
         f"Response rate pelanggan yang belum pernah menerima kampanye **{pct(A.loc[A.Ever_Accepted == 0, 'Response'].mean())}**, "
         f"yang pernah **{pct(A.loc[A.Ever_Accepted == 1, 'Response'].mean())}**; pelanggan yang belanja ≤ 24 hari terakhir **{pct(rec)}**. "
         f"Response rate keseluruhan hanya **{pct(A.Response.mean())}**, tetapi segmen S1 **{pct(A[A.Segment == SEGMENTS[0]].Response.mean())}** dan segmen lain hanya 7–12%. "
         f"Pembelian diskon hampir tidak berkorelasi dengan belanja (ρ = {fmt2(stats.spearmanr(A.NumDealsPurchases, A.MntTotal).statistic)}).",
         "Riwayat respons lebih mencerminkan **sifat pelanggan** (minat, keterlibatan) daripada efek kampanye.",
         "Tidak ada kelompok pembanding yang tidak menerima kampanye, jadi data ini **tidak bisa membuktikan promosi meningkatkan pembelian**."),
        ("3. Katalog paling erat dengan belanja tinggi; kunjungan web dipengaruhi profil pelanggan (Place)",
         f"ρ katalog–belanja **{fmt2(stats.spearmanr(Ai.NumCatalogPurchases, Ai.MntTotal).statistic)}** (terkuat di antara kanal). "
         f"ρ kunjungan web–belanja **{fmt2(stats.spearmanr(Ai.NumWebVisitsMonth, Ai.MntTotal).statistic)}** secara total, tetapi pada kelompok pendapatan yang sama "
         f"menjadi **{fmt2(web_q.min())} s.d. {fmt2(web_q.max())}** (tidak negatif).",
         "Contoh *confounding*: pelanggan berpendapatan rendah sering mengunjungi web tetapi belanjanya kecil. Jadi kunjungan web bukan penyebab belanja rendah.",
         "Arah sebab-akibat katalog ↔ belanja tidak diketahui: katalog mungkin dikirim ke pelanggan yang memang sudah belanja besar."),
    ]
    for judul, bukti, tafsir, batas in ins:
        with st.container(border=True):
            st.markdown(f"**{judul}**")
            st.markdown(f"**Bukti:** {bukti}")
            st.markdown(f"**Korelasi/kausalitas & confounder:** {tafsir}")
            st.markdown(f"**Keterbatasan:** {batas}")

    st.subheader("Definisi KPI")
    st.markdown("""
| KPI | Definisi |
|---|---|
| Jumlah pelanggan | jumlah baris setelah cleaning (1 baris = 1 pelanggan) |
| Total belanja | Σ MntTotal (Anggur + Buah + Daging + Ikan + Manisan + Gold, 2 tahun terakhir) |
| Median belanja | median MntTotal |
| Response rate | % pelanggan yang menerima kampanye terakhir |
| Pernah menerima kampanye | % pelanggan yang menerima minimal 1 dari kampanye 1–5 |
""")
    with st.expander("Lihat data terfilter"):
        st.dataframe(df, width="stretch")
