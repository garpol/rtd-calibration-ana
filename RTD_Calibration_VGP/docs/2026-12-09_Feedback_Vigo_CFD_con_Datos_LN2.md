# Revisión de la Actualización CFD de Vigo (26-Nov-2026) y Feedback con Datos Reales de $\text{LN}_2$

**Documento fuente guardado:** `2026-11-26_Vigo_Actualizacion_CFD_Bellon.pptx` (Alejandro Bellón Brañas, Universidade de Vigo)  
**Datos experimentales cruzados:** Campaña de calibración masiva DUNE FD en $\text{LN}_2$ (`RTD_Calibration_VGP/data/`), 19 sets sin sensores descartados (76 runs válidos de $\ge 40\text{ min}$) y análisis detallado del **Calibration Set 59** (`24/09/2025`, Runs 2–5).

---

## 1. Resumen de lo que presenta Vigo (Slides 1–17)

1. **Sensibilidad numérica del CFD (`Run B`: 30 it/paso vs `Run C`: 40 it/paso, $h = 7.5\text{ W/m}^2\text{K}$, $Q_{\text{in}} = 8.751\text{ W}$, modelo de Lee $r = 8\text{ s}^{-1}$, ventana $0\text{–}1200\text{ s} = 20\text{ min}$):**
   - El balance energético global ($Q_{\text{out}} = 8.847\text{ vs }8.851\text{ W}$), el salto térmico de capa ($10.13\text{ mK}$) y **la amplitud del dipolo térmico en la corona ($2b \approx 1.01\text{ y }1.08\text{ mK}$)** son robustos y no cambian con las iteraciones.
   - Lo único caótico/sensible a perturbaciones minúsculas es **la trayectoria angular del lado frío $\theta_0(t)$** a partir de $t \approx 470\text{ s}$ (`B` gira $213^\circ$, `C` gira $135^\circ$).
2. **Duda central de Vigo al comparar con "Fig. 20" (ProtoDUNE / Antonova et al., media $0.92\text{ mK}$, rango $0.31\text{–}1.56\text{ mK}$):**
   - Como aquel artículo antiguo no detallaba la fórmula exacta de la Fig. 20, Alejandro prueba **dos definiciones**:
     - **Opción 1 (Dispersión temporal *dentro* de una sola run de $1200\text{ s}$):** la forma en V sale siempre ($r \approx 0.88\text{–}0.95$), pero la magnitud media de `0.92 mK` solo la alcanza `Run B` (`0.81–0.97 mK`), mientras que `Run C` (`0.59–0.79 mK`) y `Run A` (`0.30–0.41 mK`) quedan por debajo.
     - **Opción 2 (Repetibilidad *entre* 4 runs independientes sorteando orientaciones del dipolo):** con Monte Carlo de 4 orientaciones aleatorias, el valor de `0.92 mK` es probable con `A` y `C`, y menos con `B`.
3. **Misterio abierto en Vigo (Slides 8, 9 y 16):**
   - Al construir la matriz $14 \times 12$ cambiando el sensor de referencia (`s1..s12`, más `s13, s14` en el centro), ven que **a igual separación angular la desviación cambia hasta `0.5 mK` según qué sensor sea la referencia**, incluso en `Run A` donde el dipolo casi no gira (persistencia $0.96$), y la pareja opuesta con mayor desviación cambia en cada run (`s3–s9` en A, `s1–s7` en B, `s2–s8` en C).

---

## 2. Feedback Clave que Resuelve sus Dudas con Nuestros Datos Reales

### A. Resolución de la aparente contradicción entre Opción 1 y Opción 2 (¡Buenas noticias para sus Runs A y C!)

En nuestra campaña actual en $\text{LN}_2$ (misma caja concéntrica y cápsula de aluminio de $\varnothing\,7\text{ cm}$ con 12 RTDs en la corona + 2 en el centro) medimos **por separado** las dos magnitudes en cada set de 4 runs (ventana estable: últimos $20\text{ min} = 1200\text{ s}$):

| Magnitud | Definición exacta en nuestro pipeline (`run.py` / `set.py`) | Valor real en **Set 59** | Mediana global campaña (**19 sets limpios, 76 runs**) | Comparación con CFD de Vigo (`0–1200 s`) |
| :--- | :--- | :---: | :---: | :--- |
| **Opción 1** *(intra-run)* | $\epsilon_{ij} = \mathrm{std}_t\big(T_i(t) - T_j(t)\big)$ dentro de $1200\text{ s}$ | **`0.32 – 0.66 mK`** *(media corona por run)* | **`0.48 mK`** *(fluido puro $\approx 0.38\text{ mK}$ tras descontar suelo DAQ de $0.28\text{ mK}$)* | Encaja de lleno entre **`Run A` (`0.30–0.41 mK`)** y **`Run C` (`0.59–0.79 mK`)**. `Run B` (`0.81–0.97 mK`) corresponde a runs con giro convectivo alto. |
| **Opción 2** *(inter-run, 4 runs)* | $E_{ij} = \mathrm{std}_{r=1..4}\big(\overline{\Delta T}_{ij}^{(r)}\big)$ entre los 4 runs (`ddof=1`) | **`1.09 mK`** *(de $0.58\text{ mK}$ a $30^\circ$ hasta $1.41\text{ mK}$ a $180^\circ$)* | **`~0.94 mK` (R1) / `0.75 mK` (R2)** *(con ref. cercana; `~1.1–1.3 mK` toda la corona)* | **Esto es lo que era la Fig. 20 (`0.92 mK`)**, y coincide exactamente con el Monte Carlo de **Opción 2 en `Run A` y `Run C`**. |

**Conclusión crucial para Vigo:**  
La "Fig. 20" (`0.92 mK`) que tomaban como referencia **es la Opción 2 (repetibilidad *entre* 4 runs)**, **no** la Opción 1. Cuando comparan su **Opción 1** con nuestra **Opción 1 real (`0.32–0.66 mK`, mediana `0.48 mK`)** y su **Opción 2** con nuestra **Opción 2 real (`~0.9–1.1 mK`)**, **desaparece la contradicción entre sus runs: `Run C` (40 it/paso, mejor convergida) y `Run A` reproducen simultáneamente tanto la dispersión intra-run como la repetibilidad inter-run.**

*(Nota instrumental importante para Opción 1)*: En los datos reales hay un suelo de ruido blanco electrónico del sistema multiplexado DAQ de $\sigma_{\text{DAQ}} \approx 0.20\text{ mK}$ por canal ($\sqrt{2}\sigma_{\text{DAQ}} \approx 0.28\text{ mK}$ entre cualquier par de sensores distintos, incluso a $30^\circ$) que en el CFD es cero y se suma en cuadratura a la fluctuación térmica del fluido:
$$\epsilon_{\text{medido}}(k) = \sqrt{(0.28\text{ mK})^2 + \epsilon_{\text{CFD}}(k)^2}.$$

---

### B. Confirmación experimental directa de la "hipótesis fuerte" de su Opción 2 (Slide 15 y 17)

Alejandro señala en la diapositiva 15 que su modelo Monte Carlo de Opción 2 descansa sobre una hipótesis fuerte que pide verificar al laboratorio: *que el perfil medio de cada run es un dipolo y que su orientación $\theta_0$ cambia aleatoriamente de una inmersión a otra sin dirección privilegiada*.

Lo hemos verificado directamente en nuestros **76 runs (19 sets $\times$ 4 inmersiones completas con extracción y calentamiento a $255\text{ K}$ entre runs)**:
1. **Estructura dipolar real:** En el Set 59, tanto las anomalías instantáneas suavizadas a $30\text{ s}$ ($53\%\text{–}85\%$ de la varianza explicada por $a + b\cos(\theta - \theta_0)$, ver `Set59_crown_spacetime_heatmap.pdf`) como los perfiles residuales promediados de cada run ($R^2 = 0.73\text{–}0.90$) son claramente dipolares ($m=1$).
2. **Orientación aleatoria entre runs (sin sesgo geométrico fijo de la caja):**
   - Dentro del propio **Set 59** (4 inmersiones el mismo día): el polo frío medio apunta a **$286^\circ$ (`s11`)** en Run 2, salta al lado opuesto **$80^\circ\text{–}85^\circ$ (`s4`)** en Runs 3 y 4, y pasa a **$135^\circ$ (`s6`)** en Run 5.
   - En el conjunto de los **76 runs limpios de la campaña**, el reparto del polo frío por sectores de $60^\circ$ alrededor de la corona es `[10, 17, 15, 8, 15, 11]` runs (media esperada para distribución uniforme pura: $12.7 \pm 3.3$; test $\chi^2 = 4.5$, $p = 0.48$). **Confirmado experimentalmente: la orientación del dipolo se re-sortea de forma uniforme entre inmersiones.**

---

### C. Respuesta a las 4 preguntas concretas de su Diapositiva 17 ("Siguientes pasos")

1. **¿Cuál de los dos análisis compara mejor las medidas y se pueden comparar offsets instantáneos?**
   - **Ambos existen y ahora les pasamos los dos del Set 59**: las 4 Vs intra-run en `Set59_rms_vs_crown_distance_ref11.pdf` + `.csv` (**Opción 1**), la repetibilidad inter-run del Set 59 (**Opción 2**, media `1.09 mK`, subiendo de `0.58 mK` a $30^\circ$ hasta `1.41 mK` a $180^\circ$), y la evolución **instantánea** de la anomalía azimutal $\delta T_i(t)$ en la corona cada $15\text{ s}$ (`Set59_crown_spacetime_heatmap.pdf`, exactamente análoga a su figura de la Slide 3).
   - Nota para evitar confusión con RTDs reales: los "offsets crudos instantáneos" $T_i(t) - T_j(t)$ llevan sumada la constante estática de calibración de fabricación de cada RTD ($50\text{–}300\text{ mK}$); una vez restada la media de cada sensor ($\delta T_i(t)$), el campo térmico instantáneo del baño tiene amplitud dipolar $2b \approx 0.30\text{–}0.87\text{ mK}$ y gira del orden de $\sim 120^\circ\text{–}200^\circ$ en $1200\text{ s}$, exactamente como en sus Runs B y C ($135^\circ\text{–}213^\circ$ en Slide 3).

2. **Balance de energía ($Q_{\text{in}} = 8.751\text{ W}$): ¿Cuánto $\text{LN}_2$ se evapora aproximadamente?**
   - Con el calor latente de vaporización del $\text{LN}_2$ a $77.4\text{ K}$ ($L_v = 199.2\text{ kJ/kg}$, $\rho = 806\text{ kg/m}^3 \implies 160.6\text{ kJ/L}$), una potencia entrante al baño de **$8.75\text{ W}$** equivale a una tasa de evaporación estacionaria de:
     $$\dot{V} = \frac{8.75\text{ W}}{160.6\text{ kJ/L}} \approx \mathbf{3.27\text{ mL/min}} \quad (\approx \mathbf{131\text{ mL}}\text{ en un run de }40\text{ min},\text{ o }0.20\text{ L/h}).$$
   - En el vaso cilíndrico interior de PTFE ($D = 12.5\text{ cm}$, área $A = 122.7\text{ cm}^2$, volumen total $\sim 2\text{ L}$, con cápsula de Al de $14\text{ cm}$ de altura sumergida), $131\text{ mL}$ (o $\sim 200\text{–}300\text{ mL}$ incluyendo pérdidas superiores por cables/tapa) suponen una bajada de nivel de **$\Delta h \approx 1.1\text{–}2.5\text{ cm}$ en 40 minutos**. Esto cuadra físicamente con lo observado en el laboratorio: durante un run de 40 min no hace falta rellenar, entre runs se repone un pequeño volumen de compensación (*boil-off compensation*), y **pasados los 40–45 min** la bajada de nivel empieza a acercar la superficie libre a la tapa superior de la cápsula de aluminio degradando la estabilidad (razón experimental por la que el corte estándar de análisis se fijó en `40 min`).

3. **¿Podemos hacer la misma matriz cambiando la referencia (Slides 8 y 9) en datos reales y por qué sale asimétrica incluso en `Run A`?**
   - **Sí: generada en `Set59_vigo_shifted_ref_matrices.pdf` / `.png`** con exactamente el mismo formato que sus diapositivas 8 y 9 (columnas `s1..s12`, filas $+180^\circ\dots -180^\circ$ + `s13 (center)` y `s14 (center)`).
   - **Se observa exactamente el mismo efecto en el laboratorio**:
     - En `Run 2`, a $180^\circ$ de separación, la pareja opuesta `s5–s11` da **`0.85 mK`** mientras la pareja perpendicular `s3–s9` da **`0.37 mK`** (un cambio de **`0.48 mK`** a igual distancia, idéntico a los `0.43–0.50 mK` de su Slide 8).
     - La pareja opuesta dominante cambia de un run a otro (`s5–s11` en Run 2, `s4–s10` en Runs 3 y 4, `s4–s10`/`s5–s11` en Run 5).
     - Los sensores centrales `s13` y `s14` muestran el mismo patrón por columnas (`0.28–0.91 mK` en Run 2, con máximo bajo `s5`, el polo del dipolo) y una media equivalente a una separación en corona de $\sim 60^\circ\text{–}90^\circ$ (cuerda geométrica igual al radio $R$).
   - **Explicación matemática sencilla del misterio abierto de sus Slides 9 y 16 (por qué ocurre incluso en `Run A` cuando el dipolo casi no gira):**  
     Para que las 12 columnas de la matriz sean idénticas hace falta que el dipolo $T(\theta,t) = a(t) + b(t)\cos(\theta - \theta_0(t))$ complete **vueltas enteras de $360^\circ$ a velocidad y amplitud constantes**. Cuando en $1200\text{ s}$ el giro es parcial ($<360^\circ$) o casi estático en torno a un eje $\bar{\theta}_0$ (como en `Run A`):
     - Cualquier fluctuación temporal de la **intensidad del dipolo $\sigma_b$** produce entre opuestos $\sigma(s_r, s_{r+6}) = 2\sigma_b\,|\cos(\theta_r - \bar{\theta}_0)|$, que es **máxima en la pareja alineada con el eje frío-caliente** y **nula en la pareja perpendicular**.
     - Cualquier pequeña **oscilación angular $\sigma_{\theta_0}$** sin giro completo produce $\sigma(s_r, s_{r+6}) \approx 2\bar{b}\sigma_{\theta_0}\,|\sin(\theta_r - \bar{\theta}_0)|$, máxima en los nodos perpendiculares y nula en los polos.  
     Por tanto, la dependencia con la referencia en ventanas de 20 min **no es un defecto numérico de su CFD**, sino una propiedad geométrica inevitable de un dipolo cuyo periodo de rotación/deriva es comparable o mayor que 20 minutos, y queda confirmada 1 a 1 en nuestros datos reales.
