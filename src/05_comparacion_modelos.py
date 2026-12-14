"""
05_comparacion_modelos.py
Tablas comparativas, graficos y seleccion del mejor metodo.

Entrada : results/tables/04_*.csv
Salida  : results/tables/05_*.csv|md, results/figures/05_*.png
"""
# %% 1. Importar bibliotecas
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
sys.path.insert(0, str(RAIZ / "src"))
import matplotlib.pyplot as plt  # noqa: E402
from comun import *  # noqa: E402,F403
from sklearn.metrics import precision_recall_curve  # noqa: E402

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
COL_MET = {"Sin balanceo": "#7F7F7F", "Undersampling": "#0072B2", "Oversampling": "#009E73",
           "SMOTE": "#D55E00", "Class Weight": "#CC79A7"}
MARC = {"Regresion logistica": "o", "Arbol de decision": "s", "Random Forest": "^"}

res = pd.read_csv(TAB / "04_resultados_prueba.csv")
cv = pd.read_csv(TAB / "04_validacion_cruzada.csv")
prob = pd.read_csv(TAB / "04_probabilidades_prueba.csv")
y_te = prob["y_real"].values
COLS = ["Accuracy", "Precision", "Recall", "F1-score", "F1 macro", "Balanced Accuracy", "PR-AUC"]

# %% 2. Tabla comparativa (formato pedido) por algoritmo
md = []
for alg in ALGORITMOS:
    t = res[res["Algoritmo"] == alg].set_index("Metodo").loc[METODOS, COLS].round(3)
    t.index.name = "Metodo"
    t.to_csv(TAB / f"05_tabla_{alg.replace(' ', '_')}.csv")
    md.append(f"### {alg}\n\n" + t.reset_index().to_markdown(index=False) + "\n")
    print(f"\n{alg}\n", t.to_string())
(TAB / "05_tablas_comparativas.md").write_text("\n".join(md), encoding="utf-8")

# %% 3. Cambios respecto al modelo sin balanceo (costo en Precision, ganancia en Recall)
base = res[res["Metodo"] == "Sin balanceo"].set_index("Algoritmo")
camb = res.copy()
for c in ["Accuracy", "Precision", "Recall", "F1 macro", "Balanced Accuracy"]:
    camb[f"d_{c}"] = camb[c].values - base.loc[camb["Algoritmo"], c].values
camb = camb[camb["Metodo"] != "Sin balanceo"][["Algoritmo", "Metodo"] + [c for c in camb if c.startswith("d_")]]
camb.round(3).to_csv(TAB / "05_cambios_vs_sin_balanceo.csv", index=False)
print(camb.round(3).to_string(index=False))

# %% 4. Seleccion del mejor metodo: se elige con la VALIDACION CRUZADA (solo entrenamiento)
# y el conjunto de prueba se usa solo para informar el resultado final.
cv["F1 macro media"] = cv["F1 macro media"].astype(float)
mejor_cv = cv.sort_values("F1 macro media", ascending=False).iloc[0]
alg_b, met_b = mejor_cv["Algoritmo"], mejor_cv["Metodo"]
print(cv.sort_values("F1 macro media", ascending=False)
        [["Algoritmo", "Metodo", "F1 macro media", "F1 macro desv", "Balanced Accuracy media", "PR-AUC media"]]
        .round(3).head(8).to_string(index=False))
print(f"\nMEJOR segun F1 macro en validacion cruzada: {alg_b} + {met_b}")
print(res[(res.Algoritmo == alg_b) & (res.Metodo == met_b)][["Algoritmo", "Metodo"] + COLS].round(3).to_string(index=False))
for c in ["F1 macro", "Balanced Accuracy", "Recall", "Precision", "PR-AUC"]:
    r = res.sort_values(c, ascending=False).iloc[0]
    print(f"Mayor {c} en prueba: {r['Algoritmo']} + {r['Metodo']} ({r[c]:.3f})")

# %% 5. Grafico: metricas por metodo y algoritmo
metr = ["Accuracy", "Recall", "F1 macro", "Balanced Accuracy"]
col_m = ["#999999", "#D55E00", "#0072B2", "#009E73"]
fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
for ax, alg in zip(axes, ALGORITMOS):
    t = res[res["Algoritmo"] == alg].set_index("Metodo").loc[METODOS]
    x = np.arange(len(METODOS)); w = 0.2
    for i, (m, c) in enumerate(zip(metr, col_m)):
        ax.bar(x + (i - 1.5) * w, t[m], w, label=m, color=c)
    ax.set_xticks(x, METODOS, rotation=30, ha="right")
    ax.set_title(alg); ax.set_ylim(0, 1.2)
axes[0].set_ylabel("Valor en el conjunto de prueba")
axes[0].legend(loc="upper left", ncol=2, frameon=False, fontsize=9)
fig.suptitle("El balanceo sube Recall y Balanced Accuracy y baja Accuracy")
fig.tight_layout()
fig.savefig(FIG / "05_comparacion_metricas.png", dpi=200)
plt.show()

# %% 6. Grafico: compromiso Precision vs Recall
fig, ax = plt.subplots(figsize=(7, 5))
for _, r in res.iterrows():
    ax.scatter(r["Recall"], r["Precision"], s=70, marker=MARC[r["Algoritmo"]],
               color=COL_MET[r["Metodo"]], edgecolor="black", linewidth=0.5)
ax.set_xlabel("Recall (cultivos que venden y fueron detectados)")
ax.set_ylabel("Precision (de los predichos como 'vende', los que venden)")
ax.set_title("Compromiso Precision-Recall")
h1 = [plt.Line2D([], [], marker="o", ls="", color=c, label=m) for m, c in COL_MET.items()]
h2 = [plt.Line2D([], [], marker=mk, ls="", color="white", markeredgecolor="black", label=a)
      for a, mk in MARC.items()]
ax.legend(handles=h1 + h2, frameon=False, fontsize=9, loc="upper right")
ax.set_xlim(0.3, 0.85); ax.set_ylim(0.3, 0.9)
fig.tight_layout()
fig.savefig(FIG / "05_precision_vs_recall.png", dpi=200)
plt.show()

# %% 7. Grafico: curvas PR de los 5 metodos para el algoritmo elegido
fig, ax = plt.subplots(figsize=(6.5, 4.8))
for met in METODOS:
    p, r, _ = precision_recall_curve(y_te, prob[f"{alg_b}|{met}"])
    ap = res[(res.Algoritmo == alg_b) & (res.Metodo == met)]["PR-AUC"].iloc[0]
    ax.plot(r, p, color=COL_MET[met], lw=1.6, label=f"{met} (PR-AUC {ap:.3f})")
ax.axhline(y_te.mean(), color="grey", ls="--", lw=1)
ax.set_xlabel("Recall"); ax.set_ylabel("Precision")
ax.set_title(f"Curvas Precision-Recall, {alg_b}")
ax.legend(frameon=False, fontsize=9, loc="upper right")
fig.tight_layout()
fig.savefig(FIG / "05_curvas_pr_algoritmo_elegido.png", dpi=200)
plt.show()

# %% 8. Grafico: estabilidad en validacion cruzada (F1 macro, media +- desv.)
fig, ax = plt.subplots(figsize=(7, 4.2))
for j, alg in enumerate(ALGORITMOS):
    t = cv[cv["Algoritmo"] == alg].set_index("Metodo").loc[METODOS]
    xs = np.arange(len(METODOS)) + (j - 1) * 0.22
    ax.errorbar(xs, t["F1 macro media"], yerr=t["F1 macro desv"], fmt=MARC[alg], color="black",
                mfc="white", capsize=3, label=alg)
ax.set_xticks(np.arange(len(METODOS)), METODOS, rotation=20, ha="right")
ax.set_ylabel("F1 macro (validacion cruzada, 5 particiones)")
ax.set_title("Resultados estables entre particiones")
ax.legend(frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(FIG / "05_validacion_cruzada_f1_macro.png", dpi=200)
plt.show()

# %% 9. Matrices de confusion: sin balanceo vs metodo elegido (mismo algoritmo)
fig, axes = plt.subplots(1, 2, figsize=(8, 3.8))
for ax, met in zip(axes, ["Sin balanceo", met_b]):
    f = res[(res.Algoritmo == alg_b) & (res.Metodo == met)].iloc[0]
    cm = np.array([[f.TN, f.FP], [f.FN, f.TP]]).astype(int)
    ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black")
    ax.set_xticks([0, 1], ["No vende", "Vende"]); ax.set_yticks([0, 1], ["No vende", "Vende"])
    ax.set_xlabel("Prediccion"); ax.set_ylabel("Real"); ax.set_title(f"{alg_b}: {met}", fontsize=10)
fig.tight_layout()
fig.savefig(FIG / "05_matrices_confusion_antes_despues.png", dpi=200)
plt.show()

# %% 10. Diagnostico: filas de prueba identicas a filas de entrenamiento
# Hay registros con las mismas variables de modelado (no existe identificador del
# productor). Si caen en train y test, el modelo puede "recordarlos". Se mide cuanto.
dfm = cargar_modelado()
X_tr, X_te, y_tr, y_te2 = dividir(dfm)
cols = NUM + CAT
h_tr = pd.util.hash_pandas_object(X_tr[cols].astype(str), index=False)
h_te = pd.util.hash_pandas_object(X_te[cols].astype(str), index=False)
en_train = h_te.isin(set(h_tr)).values
diag = pd.DataFrame({
    "indicador": ["filas_prueba", "filas_prueba_con_copia_en_entrenamiento", "porcentaje"],
    "valor": [len(X_te), int(en_train.sum()), round(en_train.mean() * 100, 2)]})
diag.to_csv(TAB / "05_diagnostico_filas_repetidas.csv", index=False)
print(diag)

# %% 11. Robustez: resultados SOLO con filas de prueba sin copia en el entrenamiento
nuevo = ~en_train
filas_r = []
for met in METODOS:
    m = construir_modelo("Random Forest", met).fit(X_tr, y_tr)
    pr = m.predict(X_te[nuevo]); pb = m.predict_proba(X_te[nuevo])[:, 1]
    r = evaluar(y_te2[nuevo], pr, pb)
    filas_r.append({"Metodo": met, "filas": int(nuevo.sum()), **{k: r[k] for k in
                    ["Accuracy", "Precision", "Recall", "F1 macro", "Balanced Accuracy", "PR-AUC"]}})
rob = pd.DataFrame(filas_r)
rob.to_csv(TAB / "05_robustez_filas_sin_copia.csv", index=False)
print(rob.round(3).to_string(index=False))
