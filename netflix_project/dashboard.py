"""
═══════════════════════════════════════════════════════════════════════════════
  NETFLIX DASHBOARD — ANÁLISIS INTERACTIVO
  Dataset: netflix_titles.csv
  Herramienta: Streamlit
═══════════════════════════════════════════════════════════════════════════════
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime

# ── Configuración de página ─────────────────────────────────────────────────
st.set_page_config(
    page_title="Netflix Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Estilos personalizados ──────────────────────────────────────────────────
st.markdown("""
    <style>
    .main { background-color: #f5f5f5; }
    .metric-card { 
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .metric-value { font-size: 32px; font-weight: bold; }
    .metric-label { font-size: 12px; opacity: 0.9; }
    </style>
""", unsafe_allow_html=True)

# ── Colores Netflix ─────────────────────────────────────────────────────────
NETFLIX_RED = "#E50914"
ACCENT_BLUE = "#2196F3"
ACCENT_GOLD = "#F5A623"
DARK_BG = "#221F1F"

# ── Cargar datos ────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, "netflix_titles.csv")
    df = pd.read_csv(csv_path)
    
    # Limpieza básica
    df = df.drop_duplicates()
    df["date_added"] = pd.to_datetime(df["date_added"], format="%B %d, %Y", errors="coerce")
    df["country_clean"] = df["country"].str.split(",").str[0].str.strip()
    df["type"] = df["type"].str.strip()
    df["main_genre"] = df["listed_in"].str.split(",").str[0].str.strip()
    df["duration_value"] = df["duration"].str.extract(r"(\d+)").astype(float)
    df["year_added"] = df["date_added"].dt.year
    df["release_decade"] = (df["release_year"] // 10 * 10).astype(str) + "s"
    
    return df

df = load_data()

# ══════════════════════════════════════════════════════════════════════════════
# TÍTULO Y DESCRIPCIÓN
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("# 🎬 NETFLIX CATALOG DASHBOARD")
st.markdown("**Análisis interactivo del catálogo de Netflix con filtros dinámicos**")
st.divider()

# ══════════════════════════════════════════════════════════════════════════════
# FILTROS EN SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

st.sidebar.markdown("## FILTERS")
st.sidebar.markdown("---")

# Content type filter: Movie or TV Show
tipos = ["Todos"] + df["type"].unique().tolist()
tipo_selected = st.sidebar.multiselect(
    "Content Type",
    options=tipos,
    default=["Todos"],
    key="tipo_filter"
)
if "Todos" in tipo_selected:
    tipo_filter = df["type"].unique()
else:
    tipo_filter = tipo_selected

# Country filter: select primary production country
paises = ["Todos"] + sorted(df["country_clean"].dropna().unique().tolist())
pais_selected = st.sidebar.selectbox(
    "Country",
    options=paises,
    index=0,
    key="pais_filter"
)
pais_filter = None if pais_selected == "Todos" else pais_selected

# Genre filter: select main genre category
generos = ["Todos"] + sorted(df["listed_in"].dropna().apply(lambda x: x.split(",")[0].strip()).unique().tolist())
genero_selected = st.sidebar.selectbox(
    "Main Genre",
    options=generos,
    index=0,
    key="genero_filter"
)
genero_filter = None if genero_selected == "Todos" else genero_selected

# Filtro: Rango de años de lanzamiento
year_min, year_max = int(df["release_year"].min()), int(df["release_year"].max())
year_range = st.sidebar.slider(
    "Release Year Range",
    min_value=year_min,
    max_value=year_max,
    value=(year_min, year_max),
    key="year_filter"
)

# Filtro: Rating
ratings = ["Todos"] + sorted(df["rating"].dropna().unique().tolist())
rating_selected = st.sidebar.multiselect(
    "Age Rating (PG, R, etc)",
    options=ratings,
    default=["Todos"],
    key="rating_filter"
)
if "Todos" in rating_selected:
    rating_filter = df["rating"].dropna().unique()
else:
    rating_filter = rating_selected

# ── Aplicar filtros ─────────────────────────────────────────────────────────
df_filtered = df[
    (df["type"].isin(tipo_filter)) &
    ((df["country_clean"] == pais_filter) | (pais_filter is None)) &
    ((df["main_genre"] == genero_filter) | (genero_filter is None)) &
    (df["release_year"].between(year_range[0], year_range[1])) &
    (df["rating"].isin(rating_filter))
].copy()

st.sidebar.markdown("---")
# Display count of filtered records
st.sidebar.markdown(f"### Filtered Records: **{len(df_filtered):,}** / {len(df):,}")

# ══════════════════════════════════════════════════════════════════════════════
# KPIs PRINCIPALES
# ══════════════════════════════════════════════════════════════════════════════

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Total Titles",
        value=f"{len(df_filtered):,}",
        delta=None
    )

with col2:
    movies_pct = (df_filtered["type"] == "Movie").sum() / len(df_filtered) * 100 if len(df_filtered) > 0 else 0
    st.metric(
        label="% Movies",
        value=f"{movies_pct:.1f}%"
    )

with col3:
    tv_pct = (df_filtered["type"] == "TV Show").sum() / len(df_filtered) * 100 if len(df_filtered) > 0 else 0
    st.metric(
        label="% Series",
        value=f"{tv_pct:.1f}%"
    )

with col4:
    avg_year = df_filtered["release_year"].mean() if len(df_filtered) > 0 else 0
    st.metric(
        label="Average Year",
        value=f"{avg_year:.0f}"
    )

st.divider()

# ══════════════════════════════════════════════════════════════════════════════
# VISUALIZACIONES EN COLUMNAS
# ══════════════════════════════════════════════════════════════════════════════

# Row 1: Distribution pie chart and top countries bar chart
with col1:
    st.subheader("Movies vs TV Shows")
    if len(df_filtered) > 0:
        tipo_counts = df_filtered["type"].value_counts()
        fig, ax = plt.subplots(figsize=(5, 4))
        colors = [NETFLIX_RED, ACCENT_BLUE]
        wedges, texts, autotexts = ax.pie(
            tipo_counts.values,
            labels=tipo_counts.index,
            autopct="%1.1f%%",
            colors=colors,
            startangle=90,
            textprops={"fontsize": 10}
        )
        for at in autotexts:
            at.set_color("white")
            at.set_fontweight("bold")
        ax.set_title("Distribución de contenido", fontsize=11, fontweight="bold", pad=10)
        st.pyplot(fig, use_container_width=True)
        plt.close()
    else:
        st.warning("Sin datos para mostrar")

# Row 1 display (top countries chart)
with col2:
    st.subheader("Top 10 Countries")
    if len(df_filtered) > 0:
        top_countries = df_filtered["country_clean"].dropna().value_counts().head(10)
        fig, ax = plt.subplots(figsize=(5.5, 4))
        bars = ax.barh(top_countries.index[::-1], top_countries.values[::-1], color=NETFLIX_RED, edgecolor="none")
        ax.set_xlabel("Número de títulos", fontsize=9)
        ax.set_title("Países con más contenido", fontsize=11, fontweight="bold", pad=10)
        ax.grid(axis="x", alpha=0.3)
        ax.set_axisbelow(True)
        for i, bar in enumerate(bars):
            w = bar.get_width()
            ax.text(w + 0.3, bar.get_y() + bar.get_height()/2, f"{int(w)}", 
                   va="center", fontsize=8, color="#555")
        st.pyplot(fig, use_container_width=True)
        plt.close()
    else:
        st.warning("Sin datos para mostrar")

# Row 2: Top genres and release decade distribution
with col1:
    st.subheader("Top 10 Genres")
    if len(df_filtered) > 0:
        genres = (
            df_filtered["listed_in"].dropna()
            .str.split(",").explode().str.strip()
            .value_counts().head(10)
        )
        fig, ax = plt.subplots(figsize=(5.5, 4))
        bars = ax.barh(genres.index[::-1], genres.values[::-1], color=ACCENT_BLUE, edgecolor="none")
        ax.set_xlabel("Frecuencia", fontsize=9)
        ax.set_title("Géneros más populares", fontsize=11, fontweight="bold", pad=10)
        ax.grid(axis="x", alpha=0.3)
        ax.set_axisbelow(True)
        st.pyplot(fig, use_container_width=True)
        plt.close()
    else:
        st.warning("Sin datos para mostrar")

# ── Gráfico 4: Distribución por Década ─────────────────────────────────────
with col2:
    st.subheader("Titles by Decade")
    if len(df_filtered) > 0:
        decade_counts = df_filtered["release_decade"].value_counts().sort_index()
        fig, ax = plt.subplots(figsize=(5.5, 4))
        ax.bar(decade_counts.index, decade_counts.values, color=ACCENT_GOLD, edgecolor="none", alpha=0.8)
        ax.set_xlabel("Década", fontsize=9)
        ax.set_ylabel("Número de títulos", fontsize=9)
        ax.set_title("Distribución por década de lanzamiento", fontsize=11, fontweight="bold", pad=10)
        ax.grid(axis="y", alpha=0.3)
        ax.set_axisbelow(True)
        plt.xticks(rotation=45)
        st.pyplot(fig, use_container_width=True)
        plt.close()
    else:
        st.warning("Sin datos para mostrar")

st.divider()

# Display filtered data table with pagination
st.subheader("Filtered Data")
if len(df_filtered) > 0:
    display_cols = ["title", "type", "country_clean", "release_year", "rating", "main_genre", "duration_value"]
    display_df = df_filtered[display_cols].copy()
    display_df.columns = ["Title", "Type", "Country", "Year", "Rating", "Genre", "Duration"]
    display_df = display_df.sort_values("Year", ascending=False)
    
    # Paginate results to improve performance with large datasets
    page_size = 20
    num_pages = (len(display_df) + page_size - 1) // page_size
    page = st.slider("Página", 1, num_pages, 1)
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    
    st.dataframe(
        display_df.iloc[start_idx:end_idx],
        use_container_width=True,
        hide_index=True
    )
    
    st.caption(f"Showing {start_idx + 1} to {min(end_idx, len(display_df))} of {len(display_df):,} records (Page {page}/{num_pages})")
else:
    st.warning("No results found for the selected filters")

st.divider()

# Display footer information
st.markdown("""
    ---
    **Netflix Dashboard** | Catalog Analysis  
    *Data Updated: 2026-06-11*
""")
