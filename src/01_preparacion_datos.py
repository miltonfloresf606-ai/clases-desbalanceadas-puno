"""
01_preparacion_datos.py
Lee la ENA 2015-2025 (cultivos), filtra Puno, crea la variable objetivo `vende`,
elimina variables que causarian fuga de informacion y guarda la base de modelado.

Entrada : data/raw/ena_puno_2015_2025.csv   (si no existe, se crea desde el Excel
          completo data/raw/ENA_2014_2025_cultivos.xlsx)
Salida  : data/processed/puno_modelado.csv, results/tables/01_*.csv
"""
# %% 1. Importar bibliotecas
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
sys.path.insert(0, str(RAIZ / "src"))
from comun import *  # noqa: E402,F403

# %% 2. Leer los datos reales
RAW_PUNO = RAW / "ena_puno_2015_2025.csv"
XLSX = RAW / "ENA_2014_2025_cultivos.xlsx"
if RAW_PUNO.exists():
    df = pd.read_csv(RAW_PUNO)
else:
    # El Excel tiene una hoja por anio. Se omite 2014 (sin superficie ni ventas).
    hojas = [pd.read_excel(XLSX, sheet_name=str(a), engine="calamine") for a in ANIOS]
    todo = pd.concat(hojas, ignore_index=True)
    print("Registros nacionales 2015-2025:", len(todo))
    df = todo[todo["Departamento"].str.upper() == "PUNO"].copy()
    df.to_csv(RAW_PUNO, index=False)       # extracto de Puno (liviano) para GitHub
print("Registros de Puno:", len(df))

# %% 3. Inspeccion de la estructura
print(df.shape)
print(df.dtypes)
print(df.describe().T.head(20))

# %% 4. Valores faltantes
faltantes = (df.isna().sum().to_frame("n_faltantes")
             .assign(pct=lambda t: (t["n_faltantes"] / len(df) * 100).round(2))
             .query("n_faltantes > 0").sort_values("pct", ascending=False))
faltantes.to_csv(TAB / "01_valores_faltantes.csv")
print(faltantes)

# %% 5. Duplicados
# La base no tiene identificador del productor; dos registros identicos pueden ser
# cultivos distintos con las mismas medidas. Se eliminan solo duplicados EXACTOS en
# todas las columnas, y se informa cuantos hay en las variables de modelado.
n_dup = int(df.duplicated().sum())
df = df.drop_duplicates().reset_index(drop=True)
print("Duplicados exactos eliminados:", n_dup)

# %% 6. Variable objetivo y seleccion de variables
# vende = 1 si el registro declara cantidad vendida > 0.
df[OBJETIVO] = (df["Cantidad vendida (en su unidad)"].fillna(0) > 0).astype(int)

renombrar = {
    "Año": "anio", "Región natural": "region_natural", "Cultivo": "cultivo",
    "Superficie cosechada (ha)": "sup_cosechada_ha",
    "Superficie sembrada (ha)": "sup_sembrada_ha",
    "Producción (kg)": "produccion_kg", "Rendimiento (kg/ha)": "rendimiento_kg_ha",
    "Meses de siembra a cosecha": "meses_siembra_cosecha",
    "Número de cosechas": "n_cosechas",
    "Tipo de cultivo (código INEI)": "tipo_cultivo",
    "Régimen de tenencia (código INEI)": "tenencia",
    "Fuente de agua (código INEI)": "fuente_agua",
}
# Variables EXCLUIDAS (fuga de informacion): ventas, precios, consumo, semilla,
# alimento animal y todas las marcas de anomalia del trabajo grupal.
base = df[list(renombrar) + [OBJETIVO]].rename(columns=renombrar)

# %% 7. Revision de valores imposibles
for c in NUM:
    print(c, "negativos:", int((base[c] < 0).sum()), "infinitos:", int(np.isinf(base[c]).sum()))
base[NUM] = base[NUM].replace([np.inf, -np.inf], np.nan)

# %% 8. Codificacion de variables categoricas
# Cultivos con menos del 1 % de los registros se agrupan en OTROS (evita cientos de
# columnas dummy). La frecuencia no usa la variable objetivo, asi que no hay fuga.
frec = base["cultivo"].value_counts(normalize=True)
principales = frec[frec >= 0.01].index
base["cultivo_grupo"] = np.where(base["cultivo"].isin(principales), base["cultivo"], "OTROS")
for c in ["region_natural", "tipo_cultivo", "tenencia", "fuente_agua", "anio"]:
    base[c] = base[c].astype("string").fillna("sin_dato")
base = base[NUM + CAT + [OBJETIVO]]
n_dup_mod = int(base.duplicated().sum())
print("Registros con variables de modelado identicas a otro:", n_dup_mod,
      "(se conservan: no hay identificador que permita decidir si son repetidos)")
print("Cultivos agrupados:", sorted(principales))

# %% 9. Guardar
base.to_csv(PROC / "puno_modelado.csv", index=False)
resumen = pd.DataFrame({
    "indicador": ["registros_puno_crudos", "duplicados_exactos_eliminados",
                  "registros_modelado", "duplicados_en_variables_modelado",
                  "vende_1", "vende_0"],
    "valor": [len(df) + n_dup, n_dup, len(base), n_dup_mod,
              int(base[OBJETIVO].sum()), int((base[OBJETIVO] == 0).sum())]})
resumen.to_csv(TAB / "01_resumen_preparacion.csv", index=False)
print(resumen)
