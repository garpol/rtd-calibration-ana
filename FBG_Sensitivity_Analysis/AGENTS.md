# Reglas obligatorias para generación y modificación de slides y análisis (DUNE, RTD vs FBG)

1. FUENTE ÚNICA DE DATOS (`reference/` y `figures/all_plateaus_master_table.csv`)
- Todos los números provienen exclusivamente de las tablas de referencia en `reference/` y de la tabla maestra por plateau (`figures/all_plateaus_master_table.csv` / `reference/plateaus_all.csv`).
- Todos los parámetros (TIME_SHIFT, trim, ventanas temporales, sensibilidades por polarización P/S y promedio, errores y R²) han sido extraídos y contrastados directamente con los Jupyter Notebooks oficiales de cada fibra.
- Nunca escribir un número que no se pueda recalcular desde estas tablas.
- Si falta un dato o una corrida fue excluida por hardware, escribir "N/A" o "EXCLUDED" con nota explícita del motivo. No estimarlo ni inventarlo.

2. ARQUITECTURA DE TABLAS DE REFERENCIA (`reference/`)
- `reference/fibers.csv`: 7 fibras (DW-3, FBGS-2, POLY-2, PEEK-1, PEEK-3, PEEK-7, PEEK-4) con sus especificaciones de coating, recubrimiento, fabricante y número de sensores.
- `reference/runs.csv`: 21 corridas experimentales (3 runs × 7 fibras) con timestamps, `time_shift_s` exacto de sincronización FBG-RTD, política de trim de asentamiento térmico y notas de adquisición.
- `reference/sensors.csv`: 17 sensores FBG con sus longitudes de onda base ($\lambda \approx 1530-1560$ nm), estado de adquisición a 76 K y notas de validez.
- `reference/sensitivity.csv`: Sensibilidades calibradas individuales por polarización (Pol P, Pol S, Mean) y valores globales del estudio de repetibilidad.
- `reference/plateaus_windows.csv`: 142 ventanas de plateau manuales extraídas de los notebooks.
- `reference/plateaus_all.csv` y `figures/all_plateaus_master_table.csv`: 352 filas (1 por sensor y plateau) con métricas de estabilidad ($\sigma_{\text{spl}}$, PTP), estado (GOOD / DRIFTING / EXCLUDED), RMS FBG y temperatura media.
- `figures/manifest.csv`: Catálogo de las 27 figuras canónicas utilizadas en las diapositivas de la presentación Beamer.

3. CÁLCULO, NO REDACCIÓN
- Calcular siempre con código (no a mano) para cada sensor:
  - $N_{\text{total}}$, $N_{\text{good}}$, fracción de plateaus quiescent.
  - Media y desviación estándar muestral ($N-1$) del RMS de los plateaus GOOD.
  - Mediana y media de todos los plateaus.
  - Coeficiente de correlación de Pearson $r$ ($\sigma_{\text{spl}}$ vs. FBG RMS).
- Usar SIEMPRE esos mismos valores exactos en recuadros de texto, tablas resumen, gráficos globales y conclusiones.
- Redondeo uniforme: 1 decimal en tablas compactas, 2 decimales en recuadros y textos explicativos.

4. CRITERIO ÚNICO Y VOCABULARIO FIJO
- `GOOD` = $\sigma_{\text{spl}} \le 1.5\text{ mK}$ y $\text{PTP} < 150\text{ mK}$.
- `DRIFTING` = resto de plateaus evaluables.
- `EXCLUDED` = datos descartados por fallo instrumental irreversible (p. ej., POLY-2 S0 en Run 1).
- Solo se usan las palabras `GOOD`, `DRIFTING` y `EXCLUDED` (nunca selected, rejected, pass).
- Todo plateau que sea clasificado como DRIFTING con $\sigma_{\text{spl}} \le 1.5\text{ mK}$ debido al PTP lleva nota explícita (PEEK-7 P4_R1 y PEEK-4 P7_R3).
- Ortografía fija: "fiber", "color" (inglés US) en toda la presentación y código.

5. PLATEAUS Y CORRIDAS
- No añadir, borrar ni reordenar plateaus. Si el número de plateaus de una fibra cambia respecto a la versión anterior, avisar antes.
- Conteos canónicos:
  - DW-3: 19 plateaus (5 en R1, 7 en R2, 7 en R3) × 4 sensores = 71 filas (S4 no disponible en R1).
  - FBGS-2: 25 plateaus (8 en R1, 9 en R2, 8 en R3) × 4 sensores = 100 filas.
  - POLY-2: 23 plateaus (9 en R1, 7 en R2, 7 en R3) × 2 sensores = 46 filas (S0 en R1 es EXCLUDED).
  - PEEK-1: 17 plateaus (8 en R1, 6 en R2, 3 en R3) × 1 sensor = 17 filas (R2 y R3 son premature runs con criostato inestable).
  - PEEK-3: 18 plateaus (7 en R1, 7 en R2, 4 en R3) × 1 sensor = 18 filas.
  - PEEK-7: 20 plateaus (7 en R1, 8 en R2, 5 en R3) × 3 sensores = 60 filas.
  - PEEK-4: 20 plateaus (7 en R1, 5 en R2, 8 en R3) × 2 sensores = 40 filas.
  - **TOTAL**: 142 plateaus de criostato, 352 evaluaciones de sensor.

6. SENSORES INDIVIDUALES Y ANOMALÍAS
- Todos los 17 sensores FBG se evalúan y muestran individualmente por separado en tablas resumen y gráficos globales (incluidos PEEK-7 S1, S2 y S3 con sus respuestas físicas individuales de 35.5 a 38.3 mK).
- Para anomalías o discrepancias bajo estudio, usar exclusivamente las frases estándar definidas:
  - PEEK-4 S1: "sensor-specific calibration / optical alignment discrepancy under study"
  - PEEK-7: "higher thermal amplitude / coating-thermal coupling under study"
  - PEEK-1 (R2 y R3): "premature runs with bath instability and poorly defined plateaus"
  - POLY-2 (S0 en R1): "excluded due to optical channel disconnect / hardware failure"

7. VERIFICACIÓN ANTES DE ENTREGAR (Obligatorio)
Ejecutar comprobación completa:
(a) Recálculo de todas las estadísticas vs. lo escrito en cada diapositiva.
(b) Verificar que $N_{\text{good}} / N_{\text{total}}$ coinciden en tabla resumen, gráficos globales y conclusiones.
(c) Verificar que `reference/plateaus_all.csv` y `figures/all_plateaus_master_table.csv` son 100% idénticos.
