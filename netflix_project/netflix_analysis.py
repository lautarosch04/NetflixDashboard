"""
=============================================================
  Análisis Exploratorio: Catálogo de Netflix
  Dataset: netflix_titles.csv (~8.800 títulos)
  Autor: Lau — DAM / Data Analytics Portfolio
=============================================================

ESTRUCTURA DEL SCRIPT
  1. Carga e inspección inicial
  2. Limpieza de datos
  3. Feature engineering
  4. Preguntas de negocio (8 análisis)
  5. Visualizaciones (guardadas como PNG)
  6. Resumen de KPIs finales
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
import os

warnings.filterwarnings("ignore")

# ────────────────────────────────────────────────────────────────────────────────
# CONFIGURACIÓN VISUAL GLOBAL
# ────────────────────────────────────────────────────────────────────────────────
# Definición de paleta de colores inspirada en Netflix con buen contraste
# para visualizaciones en fondo claro. Cada color tiene un propósito específico:
NETFLIX_RED   = "#E50914"   # Color primario Netflix - usado para películas
DARK_BG       = "#221F1F"   # Gris oscuro para fondos y elementos secundarios
MID_GRAY      = "#564D4D"   # Gris medio para elementos de transición
LIGHT_GRAY    = "#F5F5F5"   # Gris claro para fondos de figuras
ACCENT_GOLD   = "#F5A623"   # Color de acento dorado para destacar valores
ACCENT_BLUE   = "#2196F3"   # Color de acento azul - usado para series de TV
# Paleta de colores categóricos para gráficos con múltiples categorías
PALETTE_CAT   = [NETFLIX_RED, ACCENT_BLUE, ACCENT_GOLD, "#4CAF50", "#9C27B0",
                 "#FF5722", "#00BCD4", "#8BC34A", "#FF9800", "#607D8B"]

# Configuración global de estilos matplotlib: tipos de fuente, tamaños, colores,
# ejes, leyendas, grilla. Esto garantiza consistencia visual en todas las gráficas
plt.rcParams.update({
    "figure.facecolor":  LIGHT_GRAY,
    "axes.facecolor":    "white",
    "axes.edgecolor":    "#CCCCCC",
    "axes.spines.top":   False,
    "axes.spines.right": False,
    "axes.labelcolor":   "#333333",
    "axes.titlesize":    13,
    "axes.titleweight":  "bold",
    "axes.titlepad":     10,
    "axes.labelsize":    11,
    "xtick.labelsize":   9,
    "ytick.labelsize":   9,
    "grid.color":        "#E0E0E0",
    "grid.linewidth":    0.7,
    "font.family":       "DejaVu Sans",
    "legend.frameon":    False,
    "legend.fontsize":   9,
})

# Directorio donde se guardarán todas las visualizaciones generadas (PNG)
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output_plots")
os.makedirs(OUTPUT_DIR, exist_ok=True)  # Crear carpeta si no existe


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  1. CARGA E INSPECCIÓN INICIAL                                              ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

print("=" * 65)
print("  NETFLIX CATALOG — ANÁLISIS EXPLORATORIO DE DATOS")
print("=" * 65)

# Cargar el archivo CSV principal con datos de Netflix
csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "netflix_titles.csv")
df_raw = pd.read_csv(csv_path)  # DataFrame original sin procesar

# Mostrar información inicial del dataset: cantidad de filas, columnas y estructura
print(f"\n  Shape original:    {df_raw.shape[0]:,} filas × {df_raw.shape[1]} columnas")
print(f"   Columnas:          {list(df_raw.columns)}")
print(f"\n{'─'*50}")
print("   TIPOS DE DATO:")
print(df_raw.dtypes.to_string())
print(f"\n{'─'*50}")
print("   VALORES NULOS por columna:")
nulls = df_raw.isnull().sum()
null_pct = (nulls / len(df_raw) * 100).round(1)
null_df = pd.DataFrame({"nulos": nulls, "%": null_pct})
print(null_df[null_df["nulos"] > 0].to_string())
print(f"\n   Duplicados exactos:  {df_raw.duplicated().sum()}")
print(f"\n   Muestra (3 filas):")
print(df_raw.head(3)[["type","title","country","release_year","listed_in","duration"]].to_string())


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  2. LIMPIEZA DE DATOS                                                       ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

print(f"\n{'='*65}")
print("  2. LIMPIEZA DE DATOS")
print("="*65)

df = df_raw.copy()

# ── 2.1 Eliminar duplicados ──────────────────────────────────────────────────
# Eliminar filas completamente idénticas que puedan distorsionar el análisis
antes = len(df)
df = df.drop_duplicates()  # Mantiene la primera ocurrencia de valores duplicados
print(f"\n  [OK] Duplicados eliminados:  {antes - len(df):,} filas  → {len(df):,} restantes")

# ── 2.2 Convertir fechas ─────────────────────────────────────────────────────
# Convertir columna date_added a formato datetime para análisis temporal
# Formato esperado: "January 1, 2020" → se convierte a objeto datetime
df["date_added"] = pd.to_datetime(df["date_added"], format="%B %d, %Y", errors="coerce")
fechas_invalidas = df["date_added"].isna().sum()  # Contar fechas que no se pudieron convertir
print(f"  [OK] date_added → datetime  ({fechas_invalidas} fechas inválidas marcadas NaT)")

# ── 2.3 Limpiar country: tomar el primer país en listas multi-país ────────────
# Algunos títulos tienen múltiples países productores: "USA, India, Canada"
# Se extrae el país primario (primero en la lista) para simplificar el análisis
df["country_clean"] = df["country"].str.split(",").str[0].str.strip()
paises_multi = df["country"].str.contains(",", na=False).sum()  # Contar filas con múltiples países
print(f"  [OK] Países multi-valor:    {paises_multi:,} filas → se usa el país primario")

# ── 2.4 Limpiar release_year: descartar años fuera de rango sensible ─────────
# Filtrar años irrealistas (antes de 1900 o después de 2022)
# Esto elimina registros con errores de entrada de datos
mask_year = df["release_year"].between(1900, 2022)  # Crear máscara booleana
df = df[mask_year]  # Mantener solo filas que cumplan el criterio
print(f"  [OK] Años fuera de rango:   {(~mask_year).sum()} filas descartadas")

# ── 2.5 Normalizar columna type ───────────────────────────────────────────────
# Limpiar espacios en blanco y validar que solo existan 2 tipos de contenido:
df["type"] = df["type"].str.strip()  # Remover espacios al inicio/final
tipos_validos = {"Movie", "TV Show"}  # Tipos válidos esperados
invalidos = ~df["type"].isin(tipos_validos)  # Identificar tipos no válidos
print(f"  [OK] Tipos inválidos:       {invalidos.sum()} filas descartadas")
df = df[~invalidos]  # Descartar filas con tipos inválidos

# ── 2.6 Extraer duración numérica ────────────────────────────────────────────
# La columna duration contiene valores como "120 min" o "2 Seasons"
# Se extrae el número y la unidad por separado para análisis más granular
df["duration_value"] = df["duration"].str.extract(r"(\d+)").astype(float)  # Número de minutos/temporadas
df["duration_unit"]  = df["duration"].str.extract(r"([a-zA-Z]+.*)")  # Unidad (min/Seasons)

print(f"\n   Shape tras limpieza:  {df.shape[0]:,} × {df.shape[1]}")


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  3. FEATURE ENGINEERING                                                     ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

print(f"\n{'='*65}")
print("  3. FEATURE ENGINEERING")
print("="*65)

# Feature Engineering: Crear variables derivadas para análisis temporal
# Extraer año y mes de la fecha de incorporación al catálogo
df["year_added"]  = df["date_added"].dt.year   # Año en que fue agregado a Netflix
df["month_added"] = df["date_added"].dt.month  # Mes en que fue agregado (1-12)

# Crear agrupaciones por décadas (1980s, 1990s, 2000s, etc.) para análisis histórico
df["decade"] = (df["release_year"] // 10 * 10).astype(str) + "s"  # Ej: 2018 → "2010s"

# Extraer género principal: algunos títulos tienen múltiples géneros separados por coma
# Se toma el primero como género principal para simplificar análisis
df["main_genre"] = df["listed_in"].str.split(",").str[0].str.strip()

# Calcular cuántos años pasaron desde el lanzamiento hasta ser agregado a Netflix
# Útil para entender si Netflix compra contenido reciente o antiguo
df["years_to_netflix"] = df["year_added"] - df["release_year"]
df["years_to_netflix"] = df["years_to_netflix"].clip(lower=0)  # Evitar valores negativos

print("\n   Columnas nuevas creadas:")
nuevas = ["year_added","month_added","decade","main_genre","years_to_netflix",
          "duration_value","duration_unit","country_clean"]
for col in nuevas:
    print(f"   • {col:22}  tipo: {df[col].dtype}  nulos: {df[col].isna().sum()}")


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  4. PREGUNTAS DE NEGOCIO                                                    ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

print(f"\n{'='*65}")
print("  4. PREGUNTAS DE NEGOCIO")
print("="*65)

# Q1: Análisis básico de distribución
# Responde: ¿Cuál es el balance entre películas y series en el catálogo?
print("\n  Q1 ─ ¿Cuántos movies y series hay?")
tipos_counts = df["type"].value_counts()  # Contar por cada tipo de contenido
for tipo, cnt in tipo_counts.items():
    pct = cnt / len(df) * 100  # Calcular porcentaje
    print(f"     {tipo:<10}  {cnt:,}  ({pct:.1f}%)")

# Q2: Análisis geográfico
# Responde: ¿Qué países producen más contenido en el catálogo?
print("\n  Q2 ─ Top 10 países por volumen de contenido")
top_countries = (
    df["country_clean"]
    .dropna()  # Eliminar valores nulos
    .value_counts()  # Contar ocurrencias
    .head(10)  # Top 10
)
for pais, cnt in top_countries.items():
    pct = cnt / df["country_clean"].notna().sum() * 100  # Porcentaje sobre totales válidos
    print(f"     {pais:<22}  {cnt:>5,}  ({pct:.1f}%)")

# Q3: Análisis de géneros
# Responde: ¿Qué géneros son más populares en el catálogo?
print("\n  Q3 ─ Top 8 géneros principales")
# Nota: listed_in puede contener múltiples géneros separados por coma
# Se usa explode() para separar y contar cada género individualmente
genres_exploded = (
    df["listed_in"]
    .dropna()
    .str.split(",")  # Separar por coma
    .explode()  # Crear una fila por cada género
    .str.strip()  # Remover espacios en blanco
    .value_counts()  # Contar ocurrencias
    .head(8)  # Top 8
)
for genre, cnt in genres_exploded.items():
    print(f"     {genre:<35}  {cnt:,}")

# Q4: Años con más lanzamientos
# Responde: ¿En qué años se produjeron más contenidos que luego llegaron a Netflix?
print("\n  Q4 ─ Años con más títulos lanzados (top 5)")
year_counts = (
    df["release_year"]  # Año de lanzamiento original
    .value_counts()  # Contar por año
    .sort_values(ascending=False)  # Ordenar descendente
    .head(5)  # Top 5
)
for yr, cnt in year_counts.items():
    print(f"     {yr}  →  {cnt:,} títulos")

# Q5: Crecimiento y evolución del catálogo
# Responde: ¿Cómo ha crecido el catálogo de Netflix a lo largo del tiempo?
print("\n  Q5 ─ Crecimiento del catálogo (year_added)")
added_yearly = (
    df["year_added"]  # Año en que fue añadido
    .dropna()  # Eliminar nulos
    .astype(int)  # Convertir a entero
    .value_counts()  # Contar
    .sort_index()  # Ordenar por año
)
for yr, cnt in added_yearly.items():
    bar = "█" * (cnt // 30)  # Crear barra visual proporcional
    print(f"     {yr}  {cnt:>5,}  {bar}")

# Q6: Diferencias en preferencias de contenido por país
# Responde: ¿Cuál es el ratio películas/series en diferentes países?
print("\n  Q6 ─ Ratio Movie/TV Show en los 5 principales países")
top5_paises = top_countries.index[:5]  # Top 5 países
for pais in top5_paises:
    sub = df[df["country_clean"] == pais]["type"].value_counts()  # Contar por tipo en ese país
    m = sub.get("Movie", 0)  # Número de películas (0 si no hay)
    s = sub.get("TV Show", 0)  # Número de series (0 si no hay)
    ratio = m / s if s > 0 else float("inf")  # Calcular ratio
    print(f"     {pais:<22}  Movie: {m:>4}  |  TV Show: {s:>4}  |  ratio: {ratio:.2f}")

# Q7: Características de duración
# Responde: ¿Cuál es la duración promedio de las películas en Netflix?
print("\n  Q7 ─ Duración media de películas (en minutos)")
movies_dur = (
    df[df["type"] == "Movie"]  # Filtrar solo películas
    ["duration_value"]  # Tomar columna de duración
    .dropna()  # Eliminar valores nulos
)
print(f"     Media:   {movies_dur.mean():.1f} min")
print(f"     Mediana: {movies_dur.median():.1f} min")
print(f"     Min/Max: {movies_dur.min():.0f} / {movies_dur.max():.0f} min")

# Q8: Tiempo de latencia en la adquisición de contenido
# Responde: ¿Cuánto tiempo despues de su lanzamiento Netflix adquiere contenido?
print("\n  Q8 ─ Años de espera media hasta llegar al catálogo")
for t in ["Movie", "TV Show"]:
    media = (
        df[df["type"] == t]  # Filtrar por tipo
        ["years_to_netflix"]  # Años hasta Netflix
        .dropna()  # Eliminar nulos
        .mean()  # Calcular promedio
    )
    print(f"     {t:<10}  →  {media:.1f} años de media")


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  5. VISUALIZACIONES                                                         ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

print(f"\n{'='*65}")
print("  5. VISUALIZACIONES")
print("="*65)


# VIZ 1: Gráfico de dona - Distribución de contenido
# Muestra el balance entre películas y series en el catálogo completo
fig, ax = plt.subplots(figsize=(6, 5))
fig.patch.set_facecolor(LIGHT_GRAY)
colors_donut = [NETFLIX_RED, ACCENT_BLUE]  # Rojo para movies, azul para TV
wedges, texts, autotexts = ax.pie(
    tipo_counts.values,
    labels=None,
    colors=colors_donut,
    autopct="%1.1f%%",  # Mostrar porcentaje
    startangle=90,
    pctdistance=0.75,
    wedgeprops=dict(width=0.5, edgecolor="white", linewidth=2)  # Crear dona
)
# Personalizar etiquetas de porcentaje
for at in autotexts:
    at.set_fontsize(12)
    at.set_fontweight("bold")
    at.set_color("white")
# Añadir leyenda y texto central
ax.legend(
    wedges, tipo_counts.index,
    loc="lower center", ncol=2, fontsize=10,
    bbox_to_anchor=(0.5, -0.05)
)
ax.set_title("Distribución de contenido\nMovies vs TV Shows", fontsize=13, fontweight="bold")
ax.text(0, 0, f"{len(df):,}\ntítulos", ha="center", va="center",
        fontsize=11, fontweight="bold", color="#333333")  # Total en el centro
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/01_movies_vs_shows.png", dpi=140, bbox_inches="tight")
plt.close()
print(f"   [OK] VIZ 1 guardada — movies vs shows")


# ── VIZ 2: Top 10 países (barh horizontal) ────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5.5))
fig.patch.set_facecolor(LIGHT_GRAY)
bars = ax.barh(
    top_countries.index[::-1],
    top_countries.values[::-1],
    color=[NETFLIX_RED if i == 9 else "#BDBDBD" for i in range(10)],
    height=0.65,
    edgecolor="none"
)
# Etiquetas de valor
for bar in bars:
    w = bar.get_width()
    ax.text(w + 20, bar.get_y() + bar.get_height() / 2,
            f"{int(w):,}", va="center", ha="left", fontsize=8.5, color="#555")
ax.set_xlabel("Número de títulos")
ax.set_title("Top 10 países por volumen de contenido")
ax.axvline(top_countries.values.mean(), color=ACCENT_GOLD, lw=1.5,
           linestyle="--", alpha=0.8, label=f"Media top10: {top_countries.values.mean():.0f}")
ax.legend(loc="lower right")
ax.grid(axis="x", alpha=0.4)
ax.set_axisbelow(True)
# Note: highlight the leading country in red
ax.text(0.98, 0.03, f"* Leading: {top_countries.index[0]}",
        transform=ax.transAxes, ha="right", fontsize=8.5,
        color=NETFLIX_RED, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/02_top_paises.png", dpi=140, bbox_inches="tight")
plt.close()
print(f"   [OK] VIZ 2 guardada — top países")


# ── VIZ 3: Top géneros (barra + color degradado) ──────────────────────────────
genres_top12 = (
    df["listed_in"].dropna().str.split(",").explode().str.strip()
    .value_counts().head(12)
)
fig, ax = plt.subplots(figsize=(9, 5.5))
fig.patch.set_facecolor(LIGHT_GRAY)
cmap = plt.cm.get_cmap("RdYlBu_r", len(genres_top12))
colors_genre = [cmap(i / len(genres_top12)) for i in range(len(genres_top12))]
bars = ax.bar(
    range(len(genres_top12)),
    genres_top12.values,
    color=colors_genre, edgecolor="none", width=0.7
)
for bar in bars:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, h + 15,
            f"{int(h):,}", ha="center", va="bottom", fontsize=7.5, color="#555")
ax.set_xticks(range(len(genres_top12)))
ax.set_xticklabels(genres_top12.index, rotation=35, ha="right", fontsize=8.5)
ax.set_ylabel("Número de apariciones")
ax.set_title("Top 12 géneros más frecuentes en el catálogo")
ax.grid(axis="y", alpha=0.4)
ax.set_axisbelow(True)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/03_top_generos.png", dpi=140, bbox_inches="tight")
plt.close()
print(f"   [OK] VIZ 3 guardada — géneros")


# ── VIZ 4: Crecimiento del catálogo (área apilada) ────────────────────────────
evol = (
    df.dropna(subset=["year_added"])
    .groupby(["year_added", "type"])
    .size()
    .unstack(fill_value=0)
    .loc[lambda x: x.index >= 2008]
)
fig, ax = plt.subplots(figsize=(9, 4.5))
fig.patch.set_facecolor(LIGHT_GRAY)
ax.stackplot(
    evol.index.astype(int),
    evol.get("Movie", pd.Series(0, index=evol.index)),
    evol.get("TV Show", pd.Series(0, index=evol.index)),
    labels=["Movies", "TV Shows"],
    colors=[NETFLIX_RED, ACCENT_BLUE],
    alpha=0.85
)
ax.set_xlabel("Año de incorporación")
ax.set_ylabel("Títulos añadidos")
ax.set_title("Evolución del catálogo — títulos incorporados por año")
ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
ax.legend(loc="upper left")
ax.grid(axis="y", alpha=0.35)
ax.set_axisbelow(True)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/04_crecimiento_catalogo.png", dpi=140, bbox_inches="tight")
plt.close()
print(f"   [OK] VIZ 4 guardada — crecimiento catálogo")


# ── VIZ 5: Distribución ratings (por tipo) ────────────────────────────────────
rating_pivot = (
    df.groupby(["rating", "type"])
    .size()
    .unstack(fill_value=0)
)
order_ratings = rating_pivot.sum(axis=1).sort_values(ascending=False).index
rating_pivot = rating_pivot.loc[order_ratings]

fig, ax = plt.subplots(figsize=(9, 5))
fig.patch.set_facecolor(LIGHT_GRAY)
x = np.arange(len(rating_pivot))
w = 0.38
ax.bar(x - w/2, rating_pivot.get("Movie", 0), width=w,
       color=NETFLIX_RED, label="Movie", edgecolor="none")
ax.bar(x + w/2, rating_pivot.get("TV Show", 0), width=w,
       color=ACCENT_BLUE, label="TV Show", edgecolor="none")
ax.set_xticks(x)
ax.set_xticklabels(rating_pivot.index, fontsize=9)
ax.set_ylabel("Número de títulos")
ax.set_title("Distribución de clasificaciones por edad (rating) y tipo")
ax.legend()
ax.grid(axis="y", alpha=0.35)
ax.set_axisbelow(True)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/05_ratings_por_tipo.png", dpi=140, bbox_inches="tight")
plt.close()
print(f"   [OK] VIZ 5 guardada — ratings")


# ── VIZ 6: Heatmap mes × año de incorporación ─────────────────────────────────
month_names = ["Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]
heat = (
    df.dropna(subset=["year_added","month_added"])
    .query("year_added >= 2015")
    .groupby(["year_added","month_added"])
    .size()
    .unstack(fill_value=0)
)
heat.columns = [month_names[int(c)-1] for c in heat.columns]
fig, ax = plt.subplots(figsize=(11, 4.5))
fig.patch.set_facecolor(LIGHT_GRAY)
sns.heatmap(
    heat, ax=ax, cmap="YlOrRd",
    linewidths=0.4, linecolor="white",
    annot=True, fmt="d", annot_kws={"size": 8},
    cbar_kws={"label": "Títulos añadidos"}
)
ax.set_title("Heatmap de incorporaciones — mes × año (desde 2015)")
ax.set_xlabel("")
ax.set_ylabel("Año")
ax.tick_params(axis="y", rotation=0)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/06_heatmap_mes_anio.png", dpi=140, bbox_inches="tight")
plt.close()
print(f"   [OK] VIZ 6 guardada — heatmap")


# VIZ 7: Distribución de duración de películas
# Histogram + Boxplot para entender la distribución y valores atípicos
movies_data = (
    df[df["type"] == "Movie"]  # Filtrar solo películas
    ["duration_value"]  # Columna de duración
    .dropna()  # Eliminar nulos
)
# Limitar a rango sensato (40-200 minutos)
movies_data = movies_data[movies_data.between(40, 200)]

fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), gridspec_kw={"width_ratios": [2,1]})
fig.patch.set_facecolor(LIGHT_GRAY)

# Subgráfico 1: Histograma con líneas de media y mediana
axes[0].hist(movies_data, bins=30, color=NETFLIX_RED, edgecolor="white",
             linewidth=0.5, alpha=0.85)
axes[0].axvline(movies_data.mean(), color=ACCENT_GOLD, lw=2,
                linestyle="--", label=f"Media: {movies_data.mean():.0f} min")
axes[0].axvline(movies_data.median(), color=ACCENT_BLUE, lw=2,
                linestyle=":", label=f"Mediana: {movies_data.median():.0f} min")
axes[0].set_xlabel("Duración (minutos)")
axes[0].set_ylabel("Frecuencia")
axes[0].set_title("Distribución de duración — películas")
axes[0].legend()
axes[0].grid(axis="y", alpha=0.35)

# Subgráfico 2: Boxplot para ver cuartiles y outliers
bp = axes[1].boxplot(
    movies_data, vert=True, patch_artist=True,
    boxprops=dict(facecolor=NETFLIX_RED, alpha=0.6),  # Caja principal
    medianprops=dict(color=ACCENT_GOLD, lw=2),  # Línea de mediana
    whiskerprops=dict(color="#555"),  # Líneas verticales
    capprops=dict(color="#555"),  # Límites
    flierprops=dict(marker=".", markersize=3, alpha=0.3, color=MID_GRAY)  # Outliers
)
axes[1].set_title("Boxplot\nduración")
axes[1].set_ylabel("Minutos")
axes[1].set_xticks([])
axes[1].grid(axis="y", alpha=0.35)

plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/07_duracion_peliculas.png", dpi=140, bbox_inches="tight")
plt.close()
print(f"   [OK] VIZ 7 guardada — duración películas")


# ── VIZ 8: Top géneros por año (líneas) ──────────────────────────────────────
top5_genres = genres_exploded.head(5).index.tolist()

# Explode géneros y filtrar por top 5 y años 2014-2021
genres_year = (
    df[df["year_added"].notna()]
    .assign(year_added=lambda x: x["year_added"].astype(int))
    .assign(genre_list=lambda x: x["listed_in"].str.split(","))
    .explode("genre_list")
    .assign(genre=lambda x: x["genre_list"].str.strip())
    [lambda x: x["genre"].isin(top5_genres) & x["year_added"].between(2014, 2021)]
    .groupby(["year_added", "genre"])
    .size()
    .unstack(fill_value=0)
)

fig, ax = plt.subplots(figsize=(10, 5))
fig.patch.set_facecolor(LIGHT_GRAY)
for i, col in enumerate(genres_year.columns):
    ax.plot(genres_year.index, genres_year[col],
            marker="o", markersize=5, lw=2,
            color=PALETTE_CAT[i], label=col)
    # Etiqueta al final de la línea
    last_val = genres_year[col].iloc[-1]
    ax.annotate(col, xy=(genres_year.index[-1], last_val),
                xytext=(5, 0), textcoords="offset points",
                fontsize=7.5, va="center", color=PALETTE_CAT[i])
ax.set_xlabel("Año de incorporación")
ax.set_ylabel("Apariciones en el catálogo")
ax.set_title("Evolución de los top 5 géneros (2014–2021)")
ax.legend(loc="upper left", fontsize=8)
ax.grid(alpha=0.35)
ax.set_axisbelow(True)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/08_evolucion_generos.png", dpi=140, bbox_inches="tight")
plt.close()
print(f"   [OK] VIZ 8 guardada — evolución géneros")


# ── VIZ 9: Dashboard resumen KPIs (figura compuesta) ─────────────────────────
fig = plt.figure(figsize=(12, 7))
fig.patch.set_facecolor("#F0F0F0")
fig.suptitle("Netflix Catalog — Dashboard Resumen", fontsize=16,
             fontweight="bold", color="#221F1F", y=0.97)

# Fila superior: KPI cards (subplot2grid)
kpi_data = [
    ("Total títulos",      f"{len(df):,}",           NETFLIX_RED),
    ("Películas",          f"{tipo_counts.get('Movie', 0):,} ({tipo_counts.get('Movie', 0)/len(df)*100:.0f}%)", ACCENT_BLUE),
    ("Series",             f"{tipo_counts.get('TV Show', 0):,} ({tipo_counts.get('TV Show', 0)/len(df)*100:.0f}%)", "#4CAF50"),
    ("Países",             f"{df['country_clean'].nunique()}", ACCENT_GOLD),
    ("País líder",         top_countries.index[0],   "#9C27B0"),
    ("Género más popular", genres_exploded.index[0][:18], "#FF5722"),
]

for i, (label, value, color) in enumerate(kpi_data):
    ax_kpi = fig.add_subplot(3, 6, i + 1)
    ax_kpi.set_facecolor("white")
    ax_kpi.set_xlim(0, 1); ax_kpi.set_ylim(0, 1)
    ax_kpi.axis("off")
    # Borde de color
    for spine in ["top","bottom","left","right"]:
        ax_kpi.spines[spine].set_visible(True)
        ax_kpi.spines[spine].set_color(color)
        ax_kpi.spines[spine].set_linewidth(2)
    ax_kpi.text(0.5, 0.62, value, ha="center", va="center",
                fontsize=11, fontweight="bold", color=color, transform=ax_kpi.transAxes)
    ax_kpi.text(0.5, 0.25, label, ha="center", va="center",
                fontsize=7.5, color="#666", transform=ax_kpi.transAxes)

# Fila media: donut + top países barh
ax_donut = fig.add_subplot(3, 3, 4)
ax_donut.set_facecolor("white")
wedges2, _, at2 = ax_donut.pie(
    tipo_counts.values, colors=[NETFLIX_RED, ACCENT_BLUE],
    autopct="%1.1f%%", startangle=90, pctdistance=0.78,
    wedgeprops=dict(width=0.45, edgecolor="white", lw=1.5)
)
for a in at2:
    a.set_fontsize(8.5); a.set_color("white"); a.set_fontweight("bold")
ax_donut.set_title("Movies vs TV Shows", fontsize=9, fontweight="bold")

ax_paises2 = fig.add_subplot(3, 3, 5)
ax_paises2.set_facecolor("white")
tc5 = top_countries.head(7)
colors_bar = [NETFLIX_RED] + ["#BDBDBD"] * 6
ax_paises2.barh(tc5.index[::-1], tc5.values[::-1],
                color=colors_bar[::-1], height=0.65, edgecolor="none")
ax_paises2.set_title("Top 7 países", fontsize=9, fontweight="bold")
ax_paises2.tick_params(labelsize=7.5)
ax_paises2.grid(axis="x", alpha=0.3)
ax_paises2.set_axisbelow(True)

ax_evol2 = fig.add_subplot(3, 3, 6)
ax_evol2.set_facecolor("white")
evol_line = df["year_added"].dropna().astype(int).value_counts().sort_index()
evol_line = evol_line[evol_line.index >= 2012]
ax_evol2.fill_between(evol_line.index, evol_line.values,
                       color=NETFLIX_RED, alpha=0.4)
ax_evol2.plot(evol_line.index, evol_line.values,
              color=NETFLIX_RED, lw=2, marker="o", markersize=4)
ax_evol2.set_title("Crecimiento catálogo", fontsize=9, fontweight="bold")
ax_evol2.tick_params(labelsize=7.5)
ax_evol2.xaxis.set_major_locator(mticker.MaxNLocator(integer=True, nbins=5))
ax_evol2.grid(alpha=0.3)
ax_evol2.set_axisbelow(True)

# Fila inferior: géneros top 8 barra
ax_gen2 = fig.add_subplot(3, 1, 3)
ax_gen2.set_facecolor("white")
g8 = genres_exploded.head(8)
bar_colors = [NETFLIX_RED if i == 0 else "#90A4AE" for i in range(8)]
ax_gen2.bar(range(len(g8)), g8.values, color=bar_colors, edgecolor="none", width=0.65)
ax_gen2.set_xticks(range(len(g8)))
ax_gen2.set_xticklabels(g8.index, rotation=25, ha="right", fontsize=8)
ax_gen2.set_title("Top 8 géneros más frecuentes", fontsize=9, fontweight="bold")
ax_gen2.grid(axis="y", alpha=0.3)
ax_gen2.set_axisbelow(True)

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig(f"{OUTPUT_DIR}/09_dashboard_resumen.png", dpi=150, bbox_inches="tight")
plt.close()
print(f"   [OK] VIZ 9 guardada — dashboard resumen")


# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  6. RESUMEN FINAL DE KPIs                                                   ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

print(f"\n{'='*65}")
print("  6. KPIs FINALES")
print("="*65)

year_mas_estrenos = df["release_year"].value_counts().idxmax()
brecha_avg = df["years_to_netflix"].dropna().mean()

print(f"""
  ┌─────────────────────────────────────────────────────┐
  │  Total títulos en catálogo   │ {len(df):>10,}           │
  │  % Películas                 │ {tipo_counts.get('Movie',0)/len(df)*100:>9.1f}%           │
  │  % Series                    │ {tipo_counts.get('TV Show',0)/len(df)*100:>9.1f}%           │
  │  Nº países representados     │ {df['country_clean'].nunique():>10}           │
  │  País líder en producción    │ {top_countries.index[0]:>22} │
  │  Género más popular          │ {genres_exploded.index[0][:22]:>22} │
  │  Año con más estrenos        │ {year_mas_estrenos:>10}           │
  │  Brecha media hasta Netflix  │ {brecha_avg:>9.1f} años         │
  │  Duración media (películas)  │ {movies_data.mean():>9.1f} min          │
  └─────────────────────────────────────────────────────┘
""")

print(f"  Gráficas guardadas en: {OUTPUT_DIR}/")
print(f"  Archivos generados:    {len(os.listdir(OUTPUT_DIR))} PNGs")
print(f"\n{'='*65}")
print("  ANÁLISIS COMPLETADO")
print("="*65)
