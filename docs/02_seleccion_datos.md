# Fase 2. Investigación y selección de datos reales

## Problemáticas evaluadas

| Criterio | A. Pobreza extrema (ENAHO) | B. Desnutrición crónica (ENDES) | C. Venta de cultivos (ENA) |
|---|---|---|---|
| Fuente | INEI, ENAHO (Sumaria y módulos 100, 200, 300) | INEI, ENDES | INEI, ENA 2015–2025 |
| Variable objetivo | Pobre extremo (1) / resto (0) | Talla/edad < −2 DE | Cultivo con venta (1) / sin venta (0) |
| Desbalance | ≈ 8:1 a 10:1 en Puno | ≈ 8:1 nacional | ≈ 6:1 en Puno |
| Datos disponibles de inmediato | No (descarga pendiente) | No (unión de varios módulos) | Sí |
| Enfoque en Puno | Sí | Sí | Sí |

### Descartadas

- **Anemia infantil en Puno:** afectó al 76,0 % de los niños de 6 a 35 meses en 2024 (ENDES). La clase de interés sería la mayoritaria, así que no sirve para este trabajo.
- **Anomalías del trabajo grupal (ENA):** solo 240 casos positivos en Puno (≈ 330:1). La etiqueta la generaron detectores automáticos a partir de las mismas variables, lo que hace el problema circular, y repetiría el trabajo grupal.

## Decisión: venta de cultivos en Puno (ENA)

- Los datos ya están disponibles (versión limpia de la ENA usada en Ciencia de Datos I, FINESI-UNAP).
- La etiqueta es real: lo que declaró el productor.
- El desbalance es moderado y demostrable.
- La muestra es grande.
- Tiene utilidad práctica: identificar cultivos y parcelas desconectados del mercado.

La pobreza extrema (ENAHO) queda como alternativa para trabajos futuros.

## Datos usados

- **Archivo de partida:** `ENA_2014_2025_cultivos.xlsx` (133 MB, no se sube a GitHub).
- **Subconjunto de Puno:** `data/raw/ena_puno_2015_2025.csv`.
- **Periodo:** 2015–2025. El año 2014 no trae los datos necesarios y 2020 no se encuestó.
- **Unidad de análisis:** registro cultivo–parcela–año.

## Reglas para evitar fuga de información

Se excluyeron como predictores:

- Variables que definen o contienen la venta: cantidad vendida, precio por unidad, valor de la venta, precio por kg.
- Variables que reparten la misma cosecha: consumo del hogar, semilla, alimento para animales.
- Marcas y votos de anomalía del trabajo grupal.

## Enlaces de referencia

- ENA 2025, resultados y base de datos: https://www.gob.pe/institucion/inei/campa%C3%B1as/142946-resultados-de-la-encuesta-nacional-agropecuaria-ena-2025
- Ficha técnica ENAHO 2024: https://proyectos.inei.gob.pe/iinei/srienaho/Descarga/DocumentosMetodologicos/2024-63/01_Ficha_Tecnica.pdf
- ENDES 2024, informe departamental de Puno: https://proyectos.inei.gob.pe/endes/2024/departamentales/Endes21/pdf/Puno.pdf
