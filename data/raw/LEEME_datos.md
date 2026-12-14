# Procedencia de los datos

- **Fuente oficial:** INEI, Encuesta Nacional Agropecuaria (ENA), capitulo 200 (cultivos
  cosechados). Un registro = un cultivo de un productor en una parcela y un anio.
  Portal de microdatos del INEI (Consulta por encuesta), ENA 2015-2019, 2021-2025.
- **Archivo de partida:** `ENA_2014_2025_cultivos.xlsx`, preparado por el grupo de Ciencia de Datos I
  (UNA Puno) a partir de `ENA_2014_2024.sav` y `03_CAP200AB.csv` (modulo 1895, 2025).
  Contiene registros limpios (sin duplicados ni codigos de relleno, cultivos con 30 o mas
  registros por anio). No existe 2020 (no se realizo la encuesta). Pesa 133 MB, por eso
  no se sube a GitHub.
- **`ena_puno_2015_2025.csv`:** extracto de ese archivo con solo los registros de Puno
  (79 148 filas, 33 columnas). Lo crea `src/01_preparacion_datos.py` si se coloca el Excel
  completo en esta carpeta.
- Las columnas de marcas de anomalia (Z-score, Isolation Forest, k-Means, DBSCAN, votos,
  anomalia) provienen del trabajo grupal y **no se usan** como variables del modelo.
