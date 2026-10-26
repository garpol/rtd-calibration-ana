# Reglas obligatorias para generación y modificación de slides (DUNE, RTD vs FBG)

1. FUENTE ÚNICA DE DATOS
- Todos los números salen de una única tabla por plateau (`figures/all_plateaus_master_table.csv` y los CSVs individuales).
- Nunca escribir un número que no se pueda recalcular desde esa tabla.
- Si falta un dato, escribir "N/A" y notificarlo. No estimarlo ni inventarlo.

2. CÁLCULO, NO REDACCIÓN
- Calcular con código (no a mano) para cada sensor:
  n total, n good, media y desviación (n-1) del RMS de los good, mediana y media de todos, r de Pearson (σspl vs RMS FBG).
- Usar SIEMPRE esos mismos valores en recuadros, tabla resumen, gráfico global y conclusiones. Redondeo: 1 decimal en tablas, 2 en recuadros.

3. CRITERIO ÚNICO Y VOCABULARIO FIJO
- GOOD = σspl ≤ 1.5 mK y PTP < 150 mK. DRIFTING = resto.
- Solo se usan las palabras GOOD y DRIFTING (nunca selected/rejected/pass).
- Todo plateau que sea rojo con σspl ≤ 1.5 mK por el PTP lleva nota explícita (PEEK-7 P4_R1 y PEEK-4 P7_R3).
- Ortografía fija: "fiber", "color" (inglés US) en toda la presentación.

4. PLATEAUS
- No añadir, borrar ni reordenar plateaus. Si el número de plateaus de una fibra cambia respecto a la versión anterior, avisar antes.
- Si un sensor no tiene datos en un run, escribir el motivo, no "nan".

5. SENSORES DUPLICADOS Y ANOMALÍAS
- Si dos o más sensores dan valores idénticos, mostrarlos como UNA fila y UN punto, con nota (PEEK-7 S1–S3).
- Si un sensor tiene un método de análisis distinto (filtro, lag, ventana), describirlo en la diapositiva de criterios o no usarlo.

6. CONCLUSIONES
- Toda afirmación comparativa ("X rinde mejor que Y") debe citar el sensor concreto y su n, y no contradecirse con ningún otro sensor del documento.
- No afirmar causas no demostradas: usar "under study" y una sola frase para cada anomalía en todo el documento:
  - PEEK-4 S1: "sensor-specific calibration / optical alignment discrepancy under study"
  - PEEK-7: "timing / clock synchronization discrepancy under study"

7. ANTES DE ENTREGAR (obligatorio)
Ejecutar comprobación completa:
(a) recálculo de todas las estadísticas vs. lo escrito en cada diapositiva,
(b) verificar que n_good/n_total coinciden en tabla, gráfico y conclusiones,
(c) lista de diferencias respecto a la versión anterior.
