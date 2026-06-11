# Netflix Catalog — Análisis Exploratorio de Datos

## Estructura
```
netflix_project/
├── netflix_analysis.py     ← Script principal
├── netflix_titles.csv      ← Dataset (sintético, reemplazar con el real de Kaggle)
├── output_plots/           ← Gráficas generadas automáticamente
│   ├── 01_movies_vs_shows.png
│   ├── 02_top_paises.png
│   ├── 03_top_generos.png
│   ├── 04_crecimiento_catalogo.png
│   ├── 05_ratings_por_tipo.png
│   ├── 06_heatmap_mes_anio.png
│   ├── 07_duracion_peliculas.png
│   ├── 08_evolucion_generos.png
│   └── 09_dashboard_resumen.png
└── README.md
```

## Cómo ejecutar
```bash
pip install pandas numpy matplotlib seaborn
python netflix_analysis.py
```

## Dataset real
Descarga el dataset original en:
https://www.kaggle.com/datasets/shivamb/netflix-shows
Renómbralo a `netflix_titles.csv` y colócalo en la misma carpeta que el script.

## Dependencias
- pandas
- numpy
- matplotlib
- seaborn
