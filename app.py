import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================================
# CONFIGURAÇÃO DA PÁGINA
# =====================================================
st.set_page_config(
    page_title="Dashboard Logístico",
    page_icon="📦",
    layout="wide"
)

# =====================================================
# CSS PERSONALIZADO
# =====================================================
st.markdown("""
<style>

.main {
    background-color: #F8F9FA;
}

div[data-testid="metric-container"]{
    background-color: white;
    border: 1px solid #E5E7EB;
    padding: 15px;
    border-radius: 12px;
    box-shadow: 0px 2px 8px rgba(0,0,0,0.08);
}

h1 {
    color: #6A0DAD;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# TÍTULO
# =====================================================
st.markdown("""
<h1 style='text-align:center;'>
📦 Dashboard Logístico
</h1>

<p style='text-align:center;font-size:18px;'>
Monitoramento de Entregas e Análise de Atrasos
</p>
""", unsafe_allow_html=True)

# =====================================================
# CARREGAMENTO DOS DADOS
# =====================================================
df = pd.read_csv("dados.csv")

# =====================================================
# REGRAS DE NEGÓCIO
# =====================================================
df["status"] = df.apply(
    lambda x: "Atrasado"
    if x["dias_reais"] > x["prazo_dias"]
    else "No prazo",
    axis=1
)

df["dias_atraso"] = (
    df["dias_reais"] - df["prazo_dias"]
).clip(lower=0)

# =====================================================
# SIDEBAR
# =====================================================
st.sidebar.header("🔎 Filtros")

transportadoras = st.sidebar.multiselect(
    "Transportadora",
    sorted(df["transportadora"].unique())
)

regioes = st.sidebar.multiselect(
    "Região",
    sorted(df["regiao"].unique())
)

status_filtro = st.sidebar.multiselect(
    "Status",
    sorted(df["status"].unique())
)

# =====================================================
# FILTROS
# =====================================================
df_filtrado = df.copy()

if transportadoras:
    df_filtrado = df_filtrado[
        df_filtrado["transportadora"].isin(transportadoras)
    ]

if regioes:
    df_filtrado = df_filtrado[
        df_filtrado["regiao"].isin(regioes)
    ]

if status_filtro:
    df_filtrado = df_filtrado[
        df_filtrado["status"].isin(status_filtro)
    ]

# =====================================================
# KPIs
# =====================================================
total_entregas = len(df_filtrado)

entregas_atrasadas = len(
    df_filtrado[df_filtrado["status"] == "Atrasado"]
)

percentual_atraso = (
    entregas_atrasadas / total_entregas * 100
    if total_entregas > 0
    else 0
)

atraso_medio = df_filtrado["dias_atraso"].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total de Entregas", total_entregas)
col2.metric("Entregas Atrasadas", entregas_atrasadas)
col3.metric("% de Atraso", f"{percentual_atraso:.1f}%")
col4.metric("Atraso Médio", f"{atraso_medio:.1f} dias")

st.divider()

# =====================================================
# MELHOR E PIOR TRANSPORTADORA
# =====================================================
media_transportadora = (
    df.groupby("transportadora")["dias_atraso"]
    .mean()
)

melhor = media_transportadora.idxmin()
pior = media_transportadora.idxmax()

c1, c2 = st.columns(2)

with c1:
    st.success(f"🏆 Melhor desempenho: {melhor}")

with c2:
    st.error(f"🚨 Maior atraso médio: {pior}")

st.divider()

# =====================================================
# GRÁFICOS
# =====================================================
col_esq, col_dir = st.columns(2)

# -----------------------------
# STATUS
# -----------------------------
status_df = (
    df_filtrado["status"]
    .value_counts()
    .reset_index()
)

status_df.columns = ["status", "quantidade"]

fig_status = px.pie(
    status_df,
    names="status",
    values="quantidade",
    hole=0.65,
    color="status",
    color_discrete_map={
        "Atrasado": "#E74C3C",
        "No prazo": "#2ECC71"
    },
    title="Status das Entregas"
)

col_esq.plotly_chart(
    fig_status,
    use_container_width=True
)

# -----------------------------
# REGIÕES
# -----------------------------
regiao_df = (
    df_filtrado["regiao"]
    .value_counts()
    .reset_index()
)

regiao_df.columns = ["regiao", "quantidade"]

fig_regiao = px.pie(
    regiao_df,
    names="regiao",
    values="quantidade",
    hole=0.65,
    title="Distribuição por Região",
    color_discrete_sequence=px.colors.sequential.Purples
)

col_dir.plotly_chart(
    fig_regiao,
    use_container_width=True
)

# =====================================================
# RANKING
# =====================================================
st.subheader("📊 Ranking de Atrasos por Transportadora")

ranking = (
    df_filtrado[df_filtrado["status"] == "Atrasado"]
    .groupby("transportadora")["dias_atraso"]
    .mean()
    .reset_index()
    .sort_values("dias_atraso", ascending=True)
)

fig_ranking = px.bar(
    ranking,
    x="dias_atraso",
    y="transportadora",
    orientation="h",
    text_auto=".1f",
    color="dias_atraso",
    color_continuous_scale="Purples",
    title="Média de Dias de Atraso"
)

st.plotly_chart(
    fig_ranking,
    use_container_width=True
)

# =====================================================
# TABELA DE ATRASADOS
# =====================================================
st.subheader("🚨 Entregas Atrasadas")

atrasadas_df = df_filtrado[
    df_filtrado["status"] == "Atrasado"
]

st.dataframe(
    atrasadas_df,
    use_container_width=True
)

# =====================================================
# TABELA COMPLETA
# =====================================================
st.subheader("📋 Todas as Entregas")

st.dataframe(
    df_filtrado,
    use_container_width=True
)