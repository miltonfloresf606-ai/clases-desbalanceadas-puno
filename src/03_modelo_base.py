"""
03_modelo_base.py
Division estratificada 80/20 y modelos SIN tratar el desbalance (linea base).

Salida: results/tables/03_*.csv, results/figures/03_*.png
"""
# %% 1. Importar bibliotecas
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
sys.path.insert(0, str(RAIZ / "src"))
import matplotlib.pyplot as plt  # noqa: E402
from comun import *  # noqa: E402,F403
from sklearn.metrics import PrecisionRecallDisplay, classification_report  # noqa: E402

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

# %% 2. Division estratificada (evita fuga: el remuestreo vendra despues, solo en train)
df = cargar_modelado()
X_tr, X_te, y_tr, y_te = dividir(df)
dist = pd.DataFrame({"conjunto": ["Entrenamiento", "Prueba"],
                     "registros": [len(y_tr), len(y_te)],
                     "vende_1": [int(y_tr.sum()), int(y_te.sum())],
                     "pct_vende": [round(y_tr.mean() * 100, 2), round(y_te.mean() * 100, 2)]})
dist.to_csv(TAB / "03_division_datos.csv", index=False)
print(dist)

# %% 3. Entrenar y evaluar los tres modelos sin balanceo
filas, matrices, probas = [], {}, {}
for alg in ALGORITMOS:
    t0 = time.time()
    modelo = construir_modelo(alg, "Sin balanceo").fit(X_tr, y_tr)
    pred = modelo.predict(X_te)
    prob = modelo.predict_proba(X_te)[:, 1]
    m = evaluar(y_te, pred, prob)
    filas.append({"Algoritmo": alg, "Metodo": "Sin balanceo", **m})
    matrices[alg] = confusion_matrix(y_te, pred)
    probas[alg] = prob
    print(f"{alg}: {time.time() - t0:.1f} s")
    print(classification_report(y_te, pred, target_names=["No vende", "Vende"], digits=3))
base = pd.DataFrame(filas)
base.to_csv(TAB / "03_modelo_base_metricas.csv", index=False)
print(base.drop(columns=["TN", "FP", "FN", "TP"]).round(3).to_string(index=False))

# %% 4. Matrices de confusion
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
for ax, alg in zip(axes, ALGORITMOS):
    cm = matrices[alg]
    ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black")
    ax.set_xticks([0, 1], ["No vende", "Vende"]); ax.set_yticks([0, 1], ["No vende", "Vende"])
    ax.set_xlabel("Prediccion"); ax.set_ylabel("Real"); ax.set_title(alg, fontsize=10)
fig.suptitle("Modelos sin balanceo: matrices de confusion en el conjunto de prueba")
fig.tight_layout()
fig.savefig(FIG / "03_matrices_confusion_base.png", dpi=200)
plt.show()

# %% 5. Curvas Precision-Recall
fig, ax = plt.subplots(figsize=(6, 4.5))
for alg, c in zip(ALGORITMOS, ["#0072B2", "#009E73", "#D55E00"]):
    PrecisionRecallDisplay.from_predictions(y_te, probas[alg], ax=ax, name=alg,
                                            curve_kwargs={"color": c})
ax.axhline(y_te.mean(), color="grey", ls="--", lw=1)
ax.text(0.02, y_te.mean() + 0.015, "azar (prevalencia)", color="#555555", fontsize=9)
ax.set_xlabel("Recall"); ax.set_ylabel("Precision")
ax.legend(loc="lower left", frameon=False)
ax.set_title("Curva Precision-Recall, modelos sin balanceo")
fig.tight_layout()
fig.savefig(FIG / "03_curvas_pr_base.png", dpi=200)
plt.show()
