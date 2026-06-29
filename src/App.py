import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

# ── página ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="Análise de Tráfego · Jakarta",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── paleta ─────────────────────────────────────────────────────
C = {
    "bg":      "#2D3E4E",
    "surface": "#354B5C",
    "surf2":   "#3D5568",
    "border":  "#4A6474",
    "green":   "#8DB89A",
    "peach":   "#F5C9A8",
    "salmon":  "#E88C7A",
    "rose":    "#D95F6A",
    "text":    "#EEF2F5",
    "muted":   "#8DA0B0",
}
SEQ = [C["green"], C["peach"], C["salmon"], C["rose"]]

def hex_to_rgba(hex_color, alpha=0.18):
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    return f"rgba({r},{g},{b},{alpha})"

# ── CSS ────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
    background-color: {C['bg']};
    color: {C['text']};
}}
.main .block-container {{
    padding: 2.5rem 3rem 4rem;
    max-width: 1100px;
    margin: 0 auto;
}}
[data-testid="stSidebar"] {{ display: none; }}
[data-testid="collapsedControl"] {{ display: none; }}

h1,h2,h3,h4 {{
    color: {C['text']} !important;
    font-weight: 600 !important;
    letter-spacing: -.025em;
}}

/* eyebrow acima dos títulos de seção */
.eyebrow {{
    font-size: .65rem; font-weight: 700;
    letter-spacing: .14em; text-transform: uppercase;
    color: {C['salmon']}; margin-bottom: .35rem;
}}
.section-title {{
    font-size: 1.25rem; font-weight: 700;
    color: {C['text']}; margin: 0 0 .35rem;
    letter-spacing: -.02em;
}}
.section-sub {{
    font-size: .83rem; color: {C['muted']};
    line-height: 1.6; margin-bottom: 1.1rem;
}}

/* KPI row */
.kpi-row {{ display:flex; gap:12px; margin-bottom:1.5rem; flex-wrap:wrap; }}
.kpi {{
    flex:1; min-width:140px;
    background: {C['surface']};
    border: 1px solid {C['border']};
    border-radius: 10px;
    padding: 1rem 1.15rem .85rem;
    position: relative; overflow: hidden;
}}
.kpi-bar {{
    position:absolute; left:0; top:0; bottom:0;
    width:3px; border-radius:10px 0 0 10px;
}}
.kpi-label {{
    font-size:.65rem; font-weight:700; letter-spacing:.09em;
    text-transform:uppercase; color:{C['muted']}; margin-bottom:5px;
}}
.kpi-value {{
    font-family:'JetBrains Mono',monospace;
    font-size:1.65rem; font-weight:600;
    color:{C['text']}; line-height:1;
}}
.kpi-sub {{
    font-size:.7rem; color:{C['muted']}; margin-top:4px;
}}

/* divider narrativo */
.divider {{
    border:none; border-top:1px solid {C['border']};
    margin: 2.5rem 0 2rem;
}}

/* insight / callout */
.callout {{
    background: {C['surface']};
    border-left: 3px solid {C['salmon']};
    border-radius: 0 8px 8px 0;
    padding: .9rem 1.15rem;
    font-size: .82rem; color: {C['muted']};
    line-height: 1.65; margin: .8rem 0 1.4rem;
}}
.callout strong {{ color: {C['text']}; }}
.callout.green  {{ border-left-color: {C['green']}; }}
.callout.rose   {{ border-left-color: {C['rose']}; }}
.callout.peach  {{ border-left-color: {C['peach']}; }}

/* upload card */
.upload-card {{
    background: {C['surface']};
    border: 2px dashed {C['border']};
    border-radius: 12px;
    padding: 3rem 2rem;
    text-align: center;
    color: {C['muted']};
}}

/* status pill */
.pill {{
    display:inline-block;
    font-size:.7rem; font-weight:600;
    padding:.22rem .75rem; border-radius:100px;
    background:{C['surf2']}; color:{C['muted']};
    margin-bottom:1.2rem;
}}
.pill.ok  {{ background:{hex_to_rgba(C['green'],0.25)}; color:{C['green']}; }}
.pill.err {{ background:{hex_to_rgba(C['rose'],0.2)};  color:{C['rose']}; }}

[data-testid="stFileUploader"] {{
    background:{C['surface']}; border-radius:10px;
    border:1px solid {C['border']}; padding:.4rem;
}}
[data-testid="stDataFrame"] {{
    border-radius:8px; border:1px solid {C['border']}; overflow:hidden;
}}
</style>
""", unsafe_allow_html=True)


# ── helpers ────────────────────────────────────────────────────
def dark_layout(fig, height=360, legend=True):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=C["muted"], family="Inter", size=11),
        height=height,
        margin=dict(l=4, r=4, t=12, b=4),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            bordercolor=C["border"], borderwidth=1,
            font=dict(size=10),
        ) if legend else dict(visible=False),
        xaxis=dict(gridcolor=C["border"], linecolor=C["border"],
                   zerolinecolor=C["border"], tickcolor=C["border"]),
        yaxis=dict(gridcolor=C["border"], linecolor=C["border"],
                   zerolinecolor=C["border"], tickcolor=C["border"]),
        colorway=SEQ,
    )
    return fig

def kpis(items):
    """items = list of (label, value, sub, color)"""
    html = '<div class="kpi-row">'
    for label, value, sub, color in items:
        html += f"""
        <div class="kpi">
            <div class="kpi-bar" style="background:{color};"></div>
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            {'<div class="kpi-sub">' + sub + '</div>' if sub else ''}
        </div>"""
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

def eyebrow(tag, title, sub=""):
    st.markdown(f'<div class="eyebrow">{tag}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if sub:
        st.markdown(f'<div class="section-sub">{sub}</div>', unsafe_allow_html=True)

def callout(text, variant=""):
    st.markdown(f'<div class="callout {variant}">{text}</div>', unsafe_allow_html=True)

def divider():
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

def los_label(eff):
    if eff >= 0.90: return "A – Fluxo Livre"
    if eff >= 0.70: return "B – Quase Livre"
    if eff >= 0.50: return "C – Estável"
    if eff >= 0.35: return "D – Próx. Instab."
    if eff >= 0.20: return "E – Instável"
    return "F – Congestionado"


# ── carga de dados ─────────────────────────────────────────────
@st.cache_data
def load_data(src_traf, src_rede, src_sens):
    df_t = pd.read_csv(src_traf)
    df_r = pd.read_csv(src_rede)
    df_s = pd.read_csv(src_sens)

    base = df_t.merge(df_s, on="sensor_id", how="left")
    df   = df_r.merge(base, on="road_id", how="left")

    for raw, std in [("average_speed", "average_speed_kmh"),
                     ("speed_limit",   "speed_limit_kmh")]:
        if raw in df.columns and std not in df.columns:
            df.rename(columns={raw: std}, inplace=True)

    df["timestamp"]        = pd.to_datetime(df["timestamp"], errors="coerce")
    df["hour"]             = df["timestamp"].dt.hour
    df["saturation"]       = df["vehicle_count"] / df["capacity_vehicles_per_hour"]
    df["speed_efficiency"] = df["average_speed_kmh"] / df["speed_limit_kmh"]
    df["speed_delta"]      = df["speed_limit_kmh"]   - df["average_speed_kmh"]
    df["LOS"]              = df["speed_efficiency"].apply(los_label)
    df["condicao_asfalto"] = df["surface_condition"].map(
        {"Baik":"Boa","Cukup":"Regular","Rusak":"Ruim"})
    return df


# ── upload / caminhos padrão ───────────────────────────────────
DEFAULT = {
    "traf": "./data/bronze/traffic_sensor_data.csv",
    "rede": "./data/bronze/road_network.csv",
    "sens": "./data/silver/sensor_data.csv",
}

def try_load():
    try:
        if all(os.path.exists(p) for p in DEFAULT.values()):
            return load_data(DEFAULT["traf"], DEFAULT["rede"], DEFAULT["sens"]), None
    except Exception as e:
        return None, str(e)
    return None, "arquivos não encontrados"

df, err = try_load()

# ── cabeçalho ──────────────────────────────────────────────────
st.markdown(f"""
<div style="padding-bottom:1.4rem;border-bottom:1px solid {C['border']};margin-bottom:1.8rem;
     display:flex;align-items:flex-end;justify-content:space-between;">
    <div>
        <div style="font-size:.65rem;font-weight:700;letter-spacing:.14em;
             text-transform:uppercase;color:{C['salmon']};margin-bottom:.3rem;">
            Smart City Jakarta · Análise Exploratória
        </div>
        <div style="font-size:1.9rem;font-weight:700;letter-spacing:-.03em;color:{C['text']};">
            🚦 Diagnóstico de Tráfego Urbano
        </div>
    </div>
    <div style="font-size:.72rem;color:{C['muted']};text-align:right;line-height:1.7;">
        traffic_sensor_data · road_network · sensor_data
    </div>
</div>
""", unsafe_allow_html=True)

# ── se não carregou localmente: pede upload ────────────────────
if df is None:
    st.markdown(f'<div class="pill err">⚠ Dados não encontrados em ./data/</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="upload-card">
        <div style="font-size:2.5rem;margin-bottom:.6rem;">📂</div>
        <div style="font-size:.95rem;font-weight:600;color:{C['text']};margin-bottom:.4rem;">
            Faça upload dos 3 arquivos CSV para começar
        </div>
        <div style="font-size:.78rem;margin-bottom:1.2rem;">
            Ou coloque-os em <code>./data/bronze/</code> e <code>./data/silver/</code>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        f1 = st.file_uploader("traffic_sensor_data.csv", type="csv")
    with col2:
        f2 = st.file_uploader("road_network.csv", type="csv")
    with col3:
        f3 = st.file_uploader("sensor_data.csv", type="csv")

    if f1 and f2 and f3:
        try:
            df = load_data(f1, f2, f3)
            st.markdown(f'<div class="pill ok">✅ {len(df):,} registros carregados</div>', unsafe_allow_html=True)
            st.rerun()
        except Exception as e:
            st.error(f"Erro ao processar os arquivos: {e}")
    st.stop()

st.markdown(f'<div class="pill ok">✅ {len(df):,} registros · {df["road_id"].nunique()} vias · {df["sensor_id"].nunique()} sensores</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# FILTROS INLINE (compactos, acima do conteúdo)
# ══════════════════════════════════════════════════════════════
with st.expander("⚙️  Filtros", expanded=False):
    fc1, fc2, fc3, fc4 = st.columns([1.5, 1.5, 1.2, 1.2])
    with fc1:
        road_opts = sorted(df["road_type"].dropna().unique().tolist())
        sel_tipos = st.multiselect("Tipo de Via", road_opts, default=road_opts)
    with fc2:
        cond_opts = [c for c in ["Boa","Regular","Ruim"] if c in df["condicao_asfalto"].dropna().unique()]
        sel_cond  = st.multiselect("Condição do Asfalto", cond_opts, default=cond_opts)
    with fc3:
        horas = st.slider("Horas", 0, 23, (0, 23))
    with fc4:
        bus_opt = st.radio("Faixa de Ônibus", ["Todas","Com faixa","Sem faixa"], horizontal=False)

dff = df[
    df["road_type"].isin(sel_tipos) &
    df["condicao_asfalto"].isin(sel_cond) &
    df["hour"].between(horas[0], horas[1])
].copy()
if bus_opt == "Com faixa":
    dff = dff[dff["has_bus_lane"] == True]
elif bus_opt == "Sem faixa":
    dff = dff[dff["has_bus_lane"] == False]


# ══════════════════════════════════════════════════════════════
# BLOCO 1 · KPIs GLOBAIS
# ══════════════════════════════════════════════════════════════
sat_med  = dff["saturation"].mean()
vel_med  = dff["average_speed_kmh"].mean()
pct_los_f = (dff["LOS"] == "F – Congestionado").mean() * 100
pct_acima = (dff["speed_delta"] < 0).mean() * 100
vol_h     = dff.groupby("hour")["vehicle_count"].sum()
v_max     = int(vol_h.max()) if not vol_h.empty else 0
h_pico    = int(vol_h.idxmax()) if not vol_h.empty else 0

kpis([
    ("Saturação Média",   f"{sat_med:.1%}",        "volume / capacidade",            C["green"] if sat_med < 0.7 else C["rose"]),
    ("Velocidade Média",  f"{vel_med:.1f} km/h",   "todos os sensores",              C["peach"]),
    ("LOS Nível F",       f"{pct_los_f:.1f}%",     "congestionamento total",         C["rose"] if pct_los_f > 5 else C["green"]),
    ("Acima do Limite",   f"{pct_acima:.1f}%",     "registros acima da vel. legal",  C["salmon"]),
    ("Pico Horário",      f"{v_max:,}".replace(",","."), f"veíc./h às {h_pico:02d}h", C["peach"]),
])


# ══════════════════════════════════════════════════════════════
# BLOCO 2 · CAPACIDADE & SATURAÇÃO
# ══════════════════════════════════════════════════════════════
divider()
eyebrow(
    "Q1.1 · Capacidade & Saturação",
    "Nenhuma via colapsa — mas algumas saturam mais que outras",
    "O índice de saturação mede quantos veículos passam por uma via em relação à sua capacidade teórica máxima. "
    "Quando ultrapassa 1,0 (100%), a via está sobrecarregada. "
    "O histograma abaixo mostra como os registros se distribuem em relação a esse limiar."
)

col_l, col_r = st.columns([1.6, 1], gap="large")

with col_l:
    sat_vals = dff["saturation"].dropna()
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=sat_vals, nbinsx=45, name="Registros",
        marker_color=C["salmon"], opacity=0.72,
    ))
    try:
        from scipy.stats import gaussian_kde
        xs = np.linspace(sat_vals.min(), sat_vals.max(), 300)
        kde = gaussian_kde(sat_vals)
        scale = len(sat_vals) * (sat_vals.max() - sat_vals.min()) / 45
        fig.add_trace(go.Scatter(
            x=xs, y=kde(xs)*scale, mode="lines", name="Curva de densidade",
            line=dict(color=C["peach"], width=2.5),
        ))
    except ImportError:
        pass
    fig.add_vline(x=1.0, line_dash="dash", line_color=C["rose"], line_width=2,
                  annotation_text="Limite 100%",
                  annotation_font=dict(color=C["rose"], size=11),
                  annotation_position="top right")
    dark_layout(fig, 310)
    fig.update_xaxes(title_text="Índice de Saturação (volume / capacidade)")
    fig.update_yaxes(title_text="Frequência")
    st.plotly_chart(fig, use_container_width=True)

with col_r:
    st.markdown(f"<div style='font-size:.7rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:{C['muted']};margin-bottom:.6rem;'>Top 10 — Vias Mais Saturadas</div>", unsafe_allow_html=True)
    top_sat = (
        dff.groupby("road_name")["saturation"]
        .mean().sort_values(ascending=True).tail(10).reset_index()
    )
    fig2 = go.Figure(go.Bar(
        y=top_sat["road_name"], x=top_sat["saturation"],
        orientation="h",
        marker=dict(
            color=top_sat["saturation"],
            colorscale=[[0,C["green"]],[0.55,C["peach"]],[1,C["rose"]]],
            showscale=False,
        ),
        text=top_sat["saturation"].apply(lambda v: f"{v:.1%}"),
        textposition="outside",
        textfont=dict(color=C["text"], size=9.5),
    ))
    dark_layout(fig2, 310, legend=False)
    fig2.update_xaxes(title_text="Saturação Média", tickformat=".0%")
    st.plotly_chart(fig2, use_container_width=True)

n_acima = int((dff["saturation"] > 1.0).sum())
callout(
    f"{'✅ <strong>Nenhuma via ultrapassa 100%</strong> da capacidade nominal no período filtrado.' if n_acima == 0 else f'⚠️ <strong>{n_acima:,} registros</strong> ultrapassam a capacidade nominal — vias em sobrecarga.'} "
    f"A saturação média é <strong>{sat_med:.1%}</strong>. "
    "Mesmo sem colapso, concentrações pontuais nos horários de pico demandam atenção.",
    "green" if n_acima == 0 else "rose"
)

# volume ao longo do dia
st.markdown(f"<div style='font-size:.7rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:{C['muted']};margin:1.2rem 0 .5rem;'>Volume médio por hora e tipo de via</div>", unsafe_allow_html=True)
hourly = dff.groupby(["hour","road_type"])["vehicle_count"].mean().reset_index()
fig3 = px.line(hourly, x="hour", y="vehicle_count", color="road_type",
               color_discrete_sequence=SEQ)
fig3.update_traces(line=dict(width=2.5))
dark_layout(fig3, 270)
fig3.update_xaxes(title_text="Hora do Dia", tickvals=list(range(0,24,2)))
fig3.update_yaxes(title_text="Veículos / hora (média)")
st.plotly_chart(fig3, use_container_width=True)


# ══════════════════════════════════════════════════════════════
# BLOCO 3 · NÍVEL DE SERVIÇO
# ══════════════════════════════════════════════════════════════
divider()
eyebrow(
    "Q1.2 & Q1.3 · Nível de Serviço",
    "Motoristas violam limites nas vias residenciais",
    "O Nível de Serviço (LOS) classifica o fluxo de A (livre) a F (congestionado) "
    "com base na razão entre velocidade real e o limite da via. "
    "Valores acima de 1,0 significam que veículos trafegam acima do permitido."
)

col_a, col_b = st.columns(2, gap="large")

with col_a:
    eff_vals = dff["speed_efficiency"].dropna()
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=eff_vals, nbinsx=50, name="Registros",
        marker_color=C["green"], opacity=0.72,
    ))
    fig.add_vline(x=0.3, line_dash="dot", line_color=C["rose"], line_width=1.8,
                  annotation_text="Crítico",
                  annotation_font=dict(color=C["rose"], size=10),
                  annotation_position="top right")
    fig.add_vline(x=0.8, line_dash="dot", line_color=C["green"], line_width=1.8,
                  annotation_text="Fluido",
                  annotation_font=dict(color=C["green"], size=10),
                  annotation_position="top left")
    dark_layout(fig, 300)
    fig.update_xaxes(title_text="Vel. Real / Limite da Via", range=[0, 2.8])
    fig.update_yaxes(title_text="Frequência")
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    los_df = dff.groupby(["road_type","LOS"]).size().reset_index(name="n")
    los_color_map = {
        "A – Fluxo Livre":    C["green"],
        "B – Quase Livre":    "#A8D4B0",
        "C – Estável":        C["peach"],
        "D – Próx. Instab.":  C["salmon"],
        "E – Instável":       "#C97060",
        "F – Congestionado":  C["rose"],
    }
    fig2 = px.sunburst(
        los_df, path=["road_type","LOS"], values="n",
        color="LOS", color_discrete_map=los_color_map,
    )
    fig2.update_traces(textinfo="label+percent parent", insidetextorientation="radial")
    dark_layout(fig2, 300)
    st.plotly_chart(fig2, use_container_width=True)

callout(
    f"<strong>{pct_acima:.1f}% dos registros</strong> mostram velocidade acima do limite — "
    "padrão típico de vias <strong>Lokal</strong> (residenciais de 20 km/h) usadas como atalhos. "
    "O efeito pêndulo das metrópoles: sob congestionamento a via trava; sob fluxo livre, vira pista de alta velocidade. "
    "Recomenda-se <em>traffic calming</em> e lombadas eletrônicas.",
    "rose" if pct_acima > 20 else "peach"
)

col_c, col_d = st.columns(2, gap="large")
with col_c:
    st.markdown(f"<div style='font-size:.7rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:{C['muted']};margin-bottom:.5rem;'>Delta de Velocidade (limite − real)</div>", unsafe_allow_html=True)
    fig3 = go.Figure(go.Histogram(
        x=dff["speed_delta"].dropna(), nbinsx=50,
        marker_color=C["peach"], opacity=0.75, name="Delta",
    ))
    fig3.add_vline(x=0, line_color=C["text"], line_width=1.5,
                   annotation_text="No limite",
                   annotation_font=dict(color=C["muted"], size=10))
    dark_layout(fig3, 260)
    fig3.update_xaxes(title_text="Delta km/h  (negativo = acima do limite)")
    fig3.update_yaxes(title_text="Frequência")
    st.plotly_chart(fig3, use_container_width=True)

with col_d:
    st.markdown(f"<div style='font-size:.7rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:{C['muted']};margin-bottom:.5rem;'>Desvio Padrão de Velocidade — Top 10 Vias</div>", unsafe_allow_html=True)
    std_df = (
        dff.groupby("road_name")["average_speed_kmh"]
        .std().sort_values(ascending=False).head(10).reset_index()
    )
    fig4 = go.Figure(go.Bar(
        x=std_df["road_name"], y=std_df["average_speed_kmh"],
        marker_color=C["salmon"], opacity=0.85,
        text=std_df["average_speed_kmh"].apply(lambda v: f"{v:.1f}"),
        textposition="outside",
        width=0.6,
    ))
    dark_layout(fig4, 260, legend=False)
    fig4.update_xaxes(tickangle=-35)
    fig4.update_yaxes(title_text="Desvio Padrão (km/h)")
    st.plotly_chart(fig4, use_container_width=True)


# ══════════════════════════════════════════════════════════════
# BLOCO 4 · INFRAESTRUTURA
# ══════════════════════════════════════════════════════════════
divider()
eyebrow(
    "Q2.1 & Q2.2 · Infraestrutura",
    "Faixa de ônibus não prejudica o fluxo — tampouco a qualidade regular do asfalto",
    "Avaliamos dois fatores estruturais: a presença de faixa exclusiva de ônibus e a qualidade do pavimento. O fluxo é bem laminar, não havendo diferenças notáveis entre as vias."
    "A análise compara a distribuição e estatísticas de velocidade entre os grupos."
)

col_a, col_b = st.columns(2, gap="large")

vel_com = dff[dff["has_bus_lane"]==True]["average_speed_kmh"].mean()
vel_sem = dff[dff["has_bus_lane"]==False]["average_speed_kmh"].mean()

with col_a:
    st.markdown(f"<div style='font-size:.7rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:{C['muted']};margin-bottom:.5rem;'>Velocidade: Com vs Sem Faixa de Ônibus</div>", unsafe_allow_html=True)
    fig = go.Figure()
    for lbl, val, cor in [("Com Faixa", True, C["green"]), ("Sem Faixa", False, C["rose"])]:
        sub = dff[dff["has_bus_lane"]==val]["average_speed_kmh"].dropna()
        fig.add_trace(go.Box(
            y=sub, name=lbl,
            marker_color=cor,
            line_color=cor,
            fillcolor=hex_to_rgba(cor, 0.18),
            boxmean="sd",
        ))
    dark_layout(fig, 300)
    fig.update_yaxes(title_text="Velocidade Média (km/h)")
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    st.markdown(f"<div style='font-size:.7rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:{C['muted']};margin-bottom:.5rem;'>Velocidade por Condição do Asfalto</div>", unsafe_allow_html=True)
    cm = {"Boa": C["green"], "Regular": C["peach"], "Ruim": C["rose"]}
    fig2 = go.Figure()
    for cond in ["Boa","Regular","Ruim"]:
        sub = dff[dff["condicao_asfalto"]==cond]["average_speed_kmh"].dropna()
        if sub.empty: continue
        fig2.add_trace(go.Box(
            y=sub, name=cond,
            marker_color=cm[cond],
            line_color=cm[cond],
            fillcolor=hex_to_rgba(cm[cond], 0.18),
            boxmean=True,
        ))
    dark_layout(fig2, 300)
    fig2.update_yaxes(title_text="Velocidade Média (km/h)")
    st.plotly_chart(fig2, use_container_width=True)

diff_vel = vel_com - vel_sem
callout(
    f"Velocidade média <strong>com faixa: {vel_com:.1f} km/h</strong> · "
    f"sem faixa: <strong>{vel_sem:.1f} km/h</strong> — diferença de {diff_vel:+.1f} km/h. "
    f"{'As distribuições são estatisticamente semelhantes: a faixa exclusiva <strong>não sacrifica a fluidez</strong> dos demais veículos.' if abs(diff_vel) < 3 else 'Diferença relevante detectada — análise estatística aprofundada é recomendada.'} "
    "Sensores são instalados apenas em vias em bom estado, criando um viés de seleção: "
    "vias com asfalto <strong>Ruim</strong> ficam fora do monitoramento.",
    "green"
)

# volume máximo por asfalto
pico_rua = dff.groupby(["road_id","condicao_asfalto"])["vehicle_count"].max().reset_index()
pico_asf = (
    pico_rua.groupby("condicao_asfalto")["vehicle_count"]
    .mean().reindex(["Boa","Regular","Ruim"]).reset_index().dropna()
)
fig3 = go.Figure(go.Bar(
    x=pico_asf["condicao_asfalto"],
    y=pico_asf["vehicle_count"],
    marker_color=[cm.get(c, C["muted"]) for c in pico_asf["condicao_asfalto"]],
    opacity=0.85,
    text=pico_asf["vehicle_count"].apply(lambda v: f"{int(v):,}".replace(",",".")),
    textposition="outside",
    width=0.45,
))
dark_layout(fig3, 260, legend=False)
fig3.update_layout(title=dict(
    text="Volume Máximo no Pico por Qualidade do Asfalto",
    font=dict(size=12, color=C["text"]), x=0,
))
fig3.update_xaxes(title_text="Qualidade do Asfalto")
fig3.update_yaxes(title_text="Média do Volume Máximo (veíc./h)")
st.plotly_chart(fig3, use_container_width=True)


# ══════════════════════════════════════════════════════════════
# BLOCO 5 · EFEITO CASCATA
# ══════════════════════════════════════════════════════════════
divider()
eyebrow(
    "Q3.1 · Dinâmica Temporal",
    "O congestionamento se propaga? Explore o efeito cascata",
    "Calculamos a correlação entre a velocidade de um sensor agora "
    "e a velocidade de outro sensor N minutos depois. "
    "Correlação alta indica que o gargalo em X antecipa o gargalo em Y."
)

sensores = sorted(dff["sensor_id"].dropna().unique().tolist())
col1, col2, col3 = st.columns([1,1,1], gap="medium")
with col1:
    sx = st.selectbox("Sensor Origem (X)", sensores, index=0)
with col2:
    sy = st.selectbox("Sensor Destino (Y)", sensores, index=min(1, len(sensores)-1))
with col3:
    lag = st.slider("Atraso (passos de 5 min)", 1, 12, 6,
                    help="6 passos × 5 min = 30 minutos de atraso")

df_pivot = (
    dff.groupby(["timestamp","sensor_id"])["average_speed_kmh"]
    .mean().unstack("sensor_id").sort_index()
)

if sx in df_pivot.columns and sy in df_pivot.columns:
    corr = round(df_pivot[sx].corr(df_pivot[sy].shift(-lag)), 3)
    cor_color = C["green"] if corr > 0.6 else (C["peach"] if corr > 0.3 else C["rose"])

    kpis([(
        f"Correlação  {sx} → {sy}  (lag {lag*5} min)",
        f"{corr:.2f}",
        "alto > 0.6 · moderado 0.3–0.6 · baixo < 0.3",
        cor_color,
    )])

    if corr > 0.6:
        msg = f"Correlação <strong>alta ({corr:.2f})</strong>: o padrão de velocidade em <strong>{sx}</strong> antecipa significativamente <strong>{sy}</strong> {lag*5} min depois — <strong>efeito cascata confirmado</strong>. Em geral, em baixos intervalos de tempo a presença de efeito cascata é notável. Isto se dá por conta do efeito explosivo de uma metrópole como Jacarta, em que as pessoas se movem em  massa."
        v = "rose"
    elif corr > 0.3:
        msg = f"Correlação <strong>moderada ({corr:.2f})</strong>: há indícios de propagação entre <strong>{sx}</strong> e <strong>{sy}</strong>, mas o efeito não é determinístico."
        v = "peach"
    else:
        msg = f"Correlação <strong>baixa ({corr:.2f})</strong>: os dois sensores operam de forma <strong>independente</strong> neste lag — sem cascata detectada."
        v = "green"
    callout(msg, v)

    amostra = df_pivot.head(120)
    fig_c = go.Figure()
    fig_c.add_trace(go.Scatter(
        x=amostra.index, y=amostra[sx],
        name=f"{sx} — agora",
        line=dict(color=C["green"], width=2.5),
    ))
    if sy in amostra.columns:
        fig_c.add_trace(go.Scatter(
            x=amostra.index, y=amostra[sy].shift(-lag),
            name=f"{sy} — +{lag*5} min",
            line=dict(color=C["rose"], width=2.5, dash="dot"),
        ))
    dark_layout(fig_c, 300)
    fig_c.update_xaxes(title_text="Horário")
    fig_c.update_yaxes(title_text="Velocidade Média (km/h)")
    st.plotly_chart(fig_c, use_container_width=True)
else:
    st.warning("Um dos sensores não possui dados no intervalo filtrado.")

# heatmap cascata
st.markdown(f"<div style='font-size:.7rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:{C['muted']};margin:1.1rem 0 .5rem;'>Matriz de Propagação — Top 15 Sensores · lag {lag*5} min</div>", unsafe_allow_html=True)
top15 = dff.groupby("sensor_id")["vehicle_count"].mean().nlargest(15).index.tolist()
if len(top15) >= 2 and all(s in df_pivot.columns for s in top15):
    df15  = df_pivot[top15].interpolate(method="time").ffill().bfill()
    df_fut = df15.shift(-lag)
    mat = pd.DataFrame(index=top15, columns=top15, dtype=float)
    for sa in top15:
        for sb in top15:
            mat.loc[sa, sb] = df15[sa].corr(df_fut[sb])
    mat = mat.astype(float)

    fig_hm = go.Figure(go.Heatmap(
        z=mat.values, x=top15, y=top15,
        colorscale=[[0,C["bg"]],[0.35,C["surf2"]],[0.65,C["salmon"]],[1,C["rose"]]],
        zmin=0, zmax=1,
        text=np.round(mat.values, 2),
        texttemplate="%{text}",
        textfont=dict(size=9, color=C["text"]),
        colorbar=dict(
            title="Correlação",
            tickfont=dict(color=C["muted"]),
            bgcolor="rgba(0,0,0,0)",
        ),
    ))
    dark_layout(fig_hm, 460, legend=False)
    fig_hm.update_xaxes(tickangle=-40)
    st.plotly_chart(fig_hm, use_container_width=True)
    callout(
        "Pares com correlação <strong>> 0,7</strong> representam rotas onde uma intervenção no sensor de origem "
        "teria efeito preventivo no destino. Use o seletor acima para investigar os pares mais críticos.",
        "peach"
    )
else:
    st.info("Dados insuficientes para a matriz de correlação com os filtros atuais.")

# ── rodapé ─────────────────────────────────────────────────────
divider()
st.markdown(f"""
<div style="text-align:center;font-size:.72rem;color:{C['muted']};padding-bottom:1rem;">
    TrafficIQ · Análise gerada a partir dos dados de sensores de Jakarta ·
    <span style="color:{C['border']};">traffic_sensor_data · road_network · sensor_data</span>
</div>
""", unsafe_allow_html=True)
