"""
02_analisis_exploratorio.py
EDA de la base de Puno: estadisticas descriptivas, frecuencia de clases, nivel de
desbalance y relacion de `vende` con las variables.

Entrada : data/processed/puno_modelado.csv
Salida  : results/tables/02_*.csv, results/figures/02_*.png
"""
# %% 1. Importar bibliotecas
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
sys.path.insert(0, str(RAIZ / "src"))
import matplotlib.pyplot as plt  # noqa: E402
from comun import *  # noqa: E402,F403

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
C_MAY, C_MIN = "#0072B2", "#D55E00"       # azul = no vende, naranja = vende

df = cargar_modelado()
print(df.shape)

# %% 2. Estadisticas descriptivas de las variables numericas
desc = df[NUM].describe().T
desc.to_csv(TAB / "02_estadisticas_descriptivas.csv")
print(desc.round(2))

# %% 3. Frecuencia absoluta y relativa de las clases
frec = df[OBJETIVO].value_counts().sort_index()
tabla = pd.DataFrame({"clase": ["No vende (0, mayoritaria)", "Vende (1, minoritaria)"],
                      "frecuencia_absoluta": frec.values,
                      "frecuencia_relativa": frec.values / frec.sum(),
                      "porcentaje": (frec.values / frec.sum() * 100).round(2)})
tabla.to_csv(TAB / "02_frecuencia_clases.csv", index=False)
IR = frec[0] / frec[1]
print(tabla)
print(f"Razon de desbalance IR = {frec[0]} / {frec[1]} = {IR:.2f} : 1")
print(f"Accuracy de un modelo que siempre predice 'no vende': {frec[0] / frec.sum():.4f}")

# %% 4. Grafico de barras de la variable objetivo
fig, ax = plt.subplots(figsize=(5.5, 4))
barras = ax.bar(["No vende (0)", "Vende (1)"], frec.values, color=[C_MAY, C_MIN])
for b, n in zip(barras, frec.values):
    ax.text(b.get_x() + b.get_width() / 2, n, f"{n:,}\n({n / frec.sum():.1%})",
            ha="center", va="bottom")
ax.set_ylabel("Registros de cultivo")
ax.set_title(f"Clases desbalanceadas: razon {IR:.1f} a 1")
ax.set_ylim(0, frec.max() * 1.18)
fig.tight_layout()
fig.savefig(FIG / "02_distribucion_clases.png", dpi=200)
plt.show()

# %% 5. Proporcion de ventas por anio
por_anio = df.groupby("anio")[OBJETIVO].agg(n="size", vende="sum")
por_anio["pct_vende"] = (por_anio["vende"] / por_anio["n"] * 100).round(2)
por_anio.to_csv(TAB / "02_vende_por_anio.csv")
print(por_anio)
fig, ax = plt.subplots(figsize=(6.5, 3.8))
ax.plot(por_anio.index.astype(str), por_anio["pct_vende"], marker="o", color=C_MIN)
ax.set_ylim(0, por_anio["pct_vende"].max() * 1.25)
ax.set_xlabel("Anio de la ENA")
ax.set_ylabel("Registros que venden (%)")
ax.set_title("La proporcion de ventas cambia poco entre anios")
fig.tight_layout()
fig.savefig(FIG / "02_vende_por_anio.png", dpi=200)
plt.show()

# %% 6. Proporcion de ventas por cultivo y otras categorias
por_cultivo = (df.groupby("cultivo_grupo")[OBJETIVO].agg(n="size", pct_vende="mean")
               .assign(pct_vende=lambda t: (t["pct_vende"] * 100).round(2))
               .sort_values("pct_vende"))
por_cultivo.to_csv(TAB / "02_vende_por_cultivo.csv")
fig, ax = plt.subplots(figsize=(6.5, 5.5))
ax.barh(por_cultivo.index, por_cultivo["pct_vende"], color=C_MIN)
ax.axvline(df[OBJETIVO].mean() * 100, color="black", ls="--", lw=1)
ax.text(df[OBJETIVO].mean() * 100 + 0.5, 0.2, "promedio general", fontsize=9)
ax.set_xlabel("Registros que venden (%)")
ax.set_title("Los cultivos de mercado venden mas que los forrajeros")
fig.tight_layout()
fig.savefig(FIG / "02_vende_por_cultivo.png", dpi=200)
plt.show()
print(por_cultivo.sort_values("pct_vende", ascending=False))

for col in ["fuente_agua", "tenencia", "tipo_cultivo", "region_natural"]:
    t = (df.groupby(col)[OBJETIVO].agg(n="size", pct_vende="mean")
         .assign(pct_vende=lambda x: (x["pct_vende"] * 100).round(2)))
    t.to_csv(TAB / f"02_vende_por_{col}.csv")
    print("\n", col); print(t)

# %% 7. Distribucion de las variables numericas segun la clase
fig, axes = plt.subplots(2, 3, figsize=(10, 6))
for ax, col in zip(axes.ravel(), NUM):
    datos = [np.log1p(df.loc[df[OBJETIVO] == k, col].clip(lower=0).dropna()) for k in (0, 1)]
    bp = ax.boxplot(datos, tick_labels=["No vende", "Vende"], patch_artist=True, showfliers=False)
    for patch, c in zip(bp["boxes"], (C_MAY, C_MIN)):
        patch.set_facecolor(c); patch.set_alpha(0.7)
    ax.set_title(col, fontsize=10)
    ax.set_ylabel("log(1 + valor)")
fig.suptitle("Variables numericas segun la clase (escala logaritmica)")
fig.tight_layout()
fig.savefig(FIG / "02_numericas_por_clase.png", dpi=200)
plt.show()

# %% 8. Interpretacion
print(f"""
INTERPRETACION
- Solo {frec[1] / frec.sum():.1%} de los registros vende parte de la cosecha: la clase 'vende'
  es minoritaria (IR = {IR:.1f}:1), desbalance moderado.
- Predecir siempre 'no vende' acierta {frec[0] / frec.sum():.1%} pero no detecta ninguna venta:
  por eso Accuracy no sirve y se usan Recall, F1 macro, Balanced Accuracy y PR-AUC.
""")
