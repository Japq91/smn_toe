#!/usr/bin/env python3
"""Genera la presentacion HTML del Entregable 4 y sus cartillas.

  e4_informe/presentacion_e4.html  diapositivas normales: titulo,
      figura y los puntos principales (CONTENIDO). Flechas o clic para
      avanzar, 'f' pantalla completa, 't' tema claro/oscuro, clic en la
      figura para ampliarla.
  e4_informe/cartillas_e4.html     apoyo del expositor, una por
      diapositiva: explicacion formal y explicacion basica (DIAPOS),
      que muestra, como leer la figura, que aprendemos y palabras clave.
      Pensada para imprimir (una por pagina).

Las figuras se incrustan (base64) desde e4_informe/figuras/, asi cada
archivo funciona solo, sin conexion. Los numeros salen del informe
(informe_e4.tex) y de data/processed/e4/; si se rehacen los calculos,
revisar los textos de DIAPOS.

Uso: python3 e4_informe/construir_presentacion_e4.py
"""
import base64
import html
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FIG = AQUI / "figuras"

# ----------------------------------------------------------------------
# Cartillas. Cada diapositiva: titulo, kicker, fig (o None), formal y
# basico (HTML, solo en las cartillas), y cart: muestra, leer (lista),
# aprendemos, palabras [(termino, definicion)]. Lo que se proyecta esta
# en CONTENIDO, mas abajo.
# ----------------------------------------------------------------------
DIAPOS = [
    dict(
        kicker="Entregable 4 · actividades d) y e) del TdR",
        titulo="Fuentes de incertidumbre, señal y tiempo de emergencia de la TSM en Niño 3.4 y Niño 1+2",
        fig=None, portada=True,
        formal="""<ul>
<li>Partición de la incertidumbre de la TSM proyectada en variabilidad interna (V), modelo (M) y escenario (S), según Szabó y Szépszó (2016).</li>
<li>Relación señal/incertidumbre total STN = G/√T y tiempo de emergencia (TOE): primer año con |G|/√V &gt; κ, con κ = 1 y 2.</li>
<li>Contraste con el tiempo de detección (ToD) de Gopika et al. (2024).</li>
<li>15 modelos CMIP6 (selección del E2) × SSP2-4.5, SSP3-7.0 y SSP5-8.5; ERSSTv5 como observación.</li>
</ul>""",
        basico="""<p>El mar frente al Perú y en el Pacífico central se está calentando. Pero cada año la temperatura sube y baja por los Niños y las Niñas.</p>
<p>Este entregable responde dos preguntas:</p>
<ul><li><b>¿Qué tan seguras son las proyecciones?</b> ¿De dónde viene la duda?</li>
<li><b>¿Desde cuándo el calentamiento es más grande que esas subidas y bajadas naturales?</b></li></ul>""",
        cart=dict(
            muestra="La portada presenta el tema del cuarto entregable: qué tan inciertas son las proyecciones de la temperatura del mar y desde cuándo el calentamiento se distingue de la variación natural.",
            leer=["Niño 3.4 es una zona del Pacífico central que se usa en todo el mundo para vigilar El Niño (índice ONI).",
                  "Niño 1+2 es la zona frente a la costa de Perú y Ecuador; con ella el ENFEN calcula el ICEN (El Niño costero)."],
            aprendemos="El estudio usa 15 modelos climáticos y tres futuros posibles de emisiones para responder cuándo el calentamiento ya no se confunde con un año Niño o Niña.",
            palabras=[("TSM", "Temperatura superficial del mar."), ("Modelo climático", "Programa de computadora que simula el clima de la Tierra."),
                      ("Escenario (SSP)", "Un futuro posible de emisiones: intermedio (2-4.5), alto (3-7.0) o muy alto (5-8.5).")]),
    ),
    dict(
        kicker="Alcance", titulo="TdR", fig=None,
        formal="""<ul>
<li><b>Actividad d)</b>: estimar las fuentes de incertidumbre (variabilidad interna, modelos, escenarios) de la TSM en Niño 3.4 y Niño 1+2, y calcular la relación señal/incertidumbre total y el TOE con metodologías revisadas.</li>
<li><b>Actividad e)</b>: estudio técnico final, entregado aparte en <code>eF_informe/</code> (Estudio final + Documento técnico).</li>
<li>TSM anual y trimestral (DJF, MAM, JJA, SON); mapas por punto de grilla en 30°S–30°N.</li>
<li>Métodos elegidos en el E1: M1 (Szabó y Szépszó 2016) y ToD (Gopika et al. 2024).</li>
</ul>""",
        basico="""<p>El contrato pide medir <b>tres tipos de duda</b> sobre la temperatura futura del mar y calcular <b>cuándo el calentamiento "se nota"</b>.</p>
<p>Se usan dos métodos que responden preguntas distintas:</p>
<ul><li><b>Emergencia</b>: ¿cuándo un año normal ya es más caliente que los años cálidos del pasado?</li>
<li><b>Detección</b>: ¿cuándo la tendencia ya se puede medir con estadística?</li></ul>""",
        cart=dict(
            muestra="Qué pide el contrato (TdR) para este entregable y con qué métodos se responde.",
            leer=["La actividad d) es este informe; la actividad e) es el estudio final, que se entrega en dos documentos aparte."],
            aprendemos="Hay dos maneras de decir que el calentamiento 'se nota': cuando supera la variación natural de un año (emergencia) y cuando la tendencia ya es medible (detección). Con el umbral exigente (κ = 2), la detección llega mucho antes.",
            palabras=[("TOE", "Tiempo de emergencia: año desde el que el calentamiento supera la variación natural."),
                      ("ToD", "Tiempo de detección: año desde el que la tendencia es estadísticamente significativa.")]),
    ),
    dict(
        kicker="Datos", titulo="Modelos, escenarios y periodo común", fig=None,
        formal="""<ul>
<li>15 modelos del E2 (un miembro cada uno), <i>historical</i> + SSP2-4.5, SSP3-7.0, SSP5-8.5: 45 pares.</li>
<li>Solo datos comunes a los 15: periodo 1901–2098 (IITM-ESM empieza en 1901 y termina en 2098–2099); ajuste en 1951–2098.</li>
<li>Mapas: solo los 3759 de 4231 puntos donde los 15 modelos y ERSSTv5 tienen océano.</li>
<li>Referencia: 1951–1980. La regresión del ToD también empieza en 1951.</li>
</ul>""",
        basico="""<p>Se trabaja con 15 modelos del clima y tres futuros de emisiones (moderado, alto y muy alto): 45 combinaciones.</p>
<p>Se usan solo los años y lugares que tienen <b>todos</b> los modelos, para comparar siempre lo mismo.</p>""",
        cart=dict(
            muestra="Qué datos se usan: 15 modelos, tres escenarios, el periodo común y la referencia.",
            leer=["45 pares = 15 modelos × 3 escenarios; cada par es una serie de temperatura del mar.",
                  "Periodo común 1901–2098: los años que tienen todos los modelos.",
                  "Referencia: el periodo desde el cual se mide el calentamiento (1951–1980). Todo el análisis empieza en 1951."],
            aprendemos="Todos los resultados comparan siempre los mismos años y lugares en todos los modelos.",
            palabras=[("ERSSTv5", "Reconstrucción de la temperatura del mar observada, de NOAA."),
                      ("Periodo común", "Los años que tienen los 15 modelos: 1901–2098.")]),
    ),
    dict(
        kicker="Método · paso 1", titulo="Señal y variabilidad natural: el ajuste polinomial", fig=None,
        formal="""<p>Para cada modelo m, escenario s y año t (Szabó y Szépszó 2016, Ec. 12.1):</p>
<p class="eq">X<sub>m,s</sub>(t) = T̄<sub>m,s</sub> + ΔT<sub>m,s</sub>(t) + ε<sub>m,s</sub>(t)</p>
<ul><li>T̄ + ΔT: polinomio de 4.º grado ajustado en 1951–2098; T̄ es su media en la referencia.</li>
<li>ΔT(t): señal de cambio. ε(t): residuo (variabilidad interna).</li>
<li>Se aplica a la TSM anual y a cada trimestre, en las cajas y en cada punto de grilla.</li></ul>""",
        basico="""<p>A la serie de temperatura, que sube y baja cada año, se le dibuja encima una <b>curva suave</b>.</p>
<ul><li>La curva es la <b>señal</b>: el calentamiento de fondo.</li>
<li>Lo que queda arriba y abajo de la curva es el <b>residuo</b>: los Niños y las Niñas. Su tamaño típico es la <b>variabilidad natural</b>.</li></ul>
<p>La curva es flexible para seguir un calentamiento que se acelera, pero no tanto como para seguir cada Niño.</p>""",
        cart=dict(
            muestra="Cómo se separa el calentamiento de fondo de las subidas y bajadas de cada año.",
            leer=["Se ajusta una curva suave (polinomio de 4.º grado) a la temperatura de cada modelo y escenario.",
                  "Señal = la curva. Residuo = la diferencia entre la temperatura de cada año y la curva. Variabilidad natural = el tamaño típico de los residuos."],
            aprendemos="Separar señal y variabilidad natural es el primer paso: todo lo demás (incertidumbre, emergencia) se calcula con estas dos cantidades.",
            palabras=[("X(t)", "Temperatura del mar en el año t, tal como la da el modelo."),
                      ("T̄", "Promedio de la curva suave en 1951–1980: el punto de partida para medir el cambio."),
                      ("Polinomio de 4.º grado", "Curva suave que puede doblarse unas pocas veces; sigue el calentamiento, no cada Niño."),
                      ("Señal (ΔT)", "Calentamiento de fondo respecto del periodo de referencia."),
                      ("Residuo (ε)", "Temperatura de un año menos la curva suave."),
                      ("Variabilidad natural", "Tamaño típico de los residuos: cuánto varía la temperatura de un año a otro sin cambio climático. En la literatura se le llama ruido."),
                      ("Referencia", "Periodo cuyo promedio es el 'cero': 1951–1980.")]),
    ),
    dict(
        kicker="Método · paso 2", titulo="Las tres fuentes de incertidumbre", fig=None,
        formal="""<p class="eq">V(t) = var<sub>m,s,τ</sub>[ε(τ)], τ ∈ [t−30, t−1] (+ media móvil de 10 años)</p>
<p class="eq">M(t) = (1/N<sub>s</sub>) Σ<sub>s</sub> var<sub>m</sub>[ΔT<sub>m,s</sub>(t)] &nbsp;·&nbsp; S(t) = var<sub>s</sub>[(1/N<sub>m</sub>) Σ<sub>m</sub> ΔT<sub>m,s</sub>(t)]</p>
<p class="eq">T = V + M + S &nbsp;·&nbsp; STN = G/√T &nbsp;·&nbsp; TOE = min{t : |G|/√V &gt; κ}</p>
<ul><li>Varianzas poblacionales; V recalculada cada año (no constante, a diferencia de Hawkins y Sutton 2009).</li>
<li>κ = 1 (Szabó y Szépszó) y κ = 2 (Hawkins y Sutton 2012).</li></ul>""",
        basico="""<p>Si preguntamos "¿cuánto se calentará el mar en 2050?", hay tres razones para no saberlo con exactitud:</p>
<ul><li><b>Variabilidad interna (V)</b>: 2050 puede ser un año Niño o Niña. No se puede reducir.</li>
<li><b>Modelo (M)</b>: cada modelo responde distinto. Se reduce mejorando los modelos.</li>
<li><b>Escenario (S)</b>: no sabemos cuánto emitiremos.</li></ul>
<p>El <b>TOE</b> es el primer año en que el calentamiento supera la variación natural.</p>""",
        cart=dict(
            muestra="Las fórmulas que separan la incertidumbre en tres partes y definen el tiempo de emergencia.",
            leer=["V mide cuánto varía la temperatura de un año a otro (Niños y Niñas).",
                  "M mide cuánto difieren los modelos entre sí.",
                  "S mide cuánto difieren los escenarios de emisiones.",
                  "κ = 1: el calentamiento iguala la variación típica de un año. κ = 2: la duplica."],
            aprendemos="Saber qué parte de la duda viene de cada fuente dice qué se puede mejorar: la de los modelos se reduce investigando; la natural, no.",
            palabras=[("Varianza", "Medida de cuánto se dispersan los valores alrededor de su promedio."),
                      ("STN", "Relación señal/incertidumbre total: calentamiento dividido entre toda la incertidumbre."),
                      ("κ (kappa)", "Umbral del TOE: 1 o 2 veces la variación natural.")]),
    ),
    dict(
        kicker="Método · paso 3", titulo="¿Por qué una variabilidad natural observada?", fig=None,
        formal="""<ul>
<li>El TOE compara la señal con la variabilidad natural √V de los modelos: si los modelos varían más o menos que la realidad, el TOE se atrasa o se adelanta.</li>
<li>El E2 mostró que los modelos sobrestiman la variabilidad de Niño 3.4 y subestiman la de Niño 1+2 (menos de la mitad de la observada).</li>
<li>Hawkins y Sutton (2012) plantean la misma pregunta (qué variabilidad usar para el ToE) y muestran que, donde los modelos varían de más, el ToE sale más tarde que con una estimación observada.</li>
<li>Por eso el TOE se repite con el nivel de variabilidad natural de ERSSTv5. Es la única prueba de sensibilidad del entregable; el reescalado es una decisión de este estudio, con la motivación de Hawkins y Sutton.</li>
</ul>""",
        basico="""<p>La emergencia ocurre cuando el calentamiento es más grande que la variación natural de un año a otro.</p>
<p>Si los modelos tienen <b>menos</b> variación natural que el mar real, el calentamiento parece sobresalir <b>antes</b> de lo que lo hará en la realidad; si tienen <b>más</b>, parece sobresalir <b>después</b>.</p>
<p>Frente al Perú los modelos varían menos de la mitad que el mar real. Por eso también calculamos la emergencia con una variación del tamaño de la observada.</p>""",
        cart=dict(
            muestra="Por qué el tiempo de emergencia se calcula también con una variabilidad natural del tamaño de la observada.",
            leer=["Variabilidad natural = variación de un año a otro sin cambio climático (El Niño, La Niña).",
                  "Emergencia = el calentamiento supera esa variabilidad natural.",
                  "Si la variabilidad natural de los modelos no es el real, el año de emergencia tampoco lo es."],
            aprendemos="El año de emergencia depende tanto del calentamiento como de la variabilidad natural; por eso se da en par: con la variabilidad natural de los modelos y con la observada.",
            palabras=[("Variabilidad natural", "Variación de la temperatura de un año a otro sin cambio climático (en la literatura, ruido)."),
                      ("Sensibilidad", "Repetir un cálculo cambiando un supuesto para ver cuánto cambia el resultado.")]),
    ),
    dict(
        kicker="Método · paso 4", titulo="Variabilidad natural observada: V de los modelos reescalada con ERSSTv5", fig=None,
        formal="""<ul><li><b>Variabilidad natural de los modelos</b>, √V(t): residuos del polinomio de los 15 modelos y 3 escenarios, en los 30 años previos a t.</li>
<li><b>Variabilidad natural observada</b>, √V<sub>corr</sub>(t): el mismo V(t), reescalado al nivel de ERSSTv5:</li></ul>
<p class="eq">V<sub>corr</sub>(t) = V(t) · Factor, &nbsp; Factor = V<sub>obs</sub>/V<sub>mod</sub></p>
<ul><li>V<sub>obs</sub> y V<sub>mod</sub>: varianza de los residuos del mismo polinomio ajustado en 1951–2025 a ERSSTv5 y a los modelos. Mismo periodo en los dos, porque con 75 años el polinomio absorbe más variabilidad que con 148.</li>
<li>Se reescala, en vez de usar V<sub>obs</sub> directamente, para conservar la evolución de V(t) en el futuro, que las observaciones no tienen. Supone que el error de los modelos es constante en el tiempo.</li>
<li>Factor = 0.377/0.549 = 0.69 (Niño 3.4) y 0.652/0.315 = 2.07 (Niño 1+2), en °C², TSM anual.</li>
<li>La señal G no cambia: es la de los modelos en los dos casos. Solo cambia la variabilidad natural que debe superar.</li></ul>""",
        basico="""<p>La <b>variabilidad natural</b> es cuánto sube y baja la temperatura de un año a otro por causas naturales. Se puede medir en dos lugares:</p>
<ul><li>En los <b>modelos</b>: cuánto varía el mar simulado.</li>
<li>En las <b>observaciones</b> (ERSSTv5): cuánto varió el mar real desde 1951.</li></ul>
<p>No coinciden. En el Pacífico central los modelos varían más que el mar real; frente al Perú, menos. Como del futuro no hay observaciones, se toma la variación de los modelos y se <b>multiplica por un factor</b> para que tenga el tamaño de la real: 0.69 en el Pacífico central (la achica) y 2.07 frente al Perú (la agranda).</p>
<p>Con más variabilidad natural, el calentamiento tarda más en sobresalir, y por eso damos dos años.</p>""",
        cart=dict(
            muestra="De dónde sale cada uno de las dos estimaciones de la variabilidad natural y por qué el tiempo de emergencia se da como un par de años.",
            leer=["En '2021 / 2015', el primer año usa la variabilidad natural de los modelos y el segundo, la variabilidad natural observada.",
                  "V_obs y V_mod miden lo mismo (varianza alrededor de la curva suave, 1951–2025), una en ERSSTv5 y otra en los modelos.",
                  "Factor menor que 1 (Niño 3.4): el mar real varía menos que los modelos y la emergencia se adelanta.",
                  "Factor mayor que 1 (Niño 1+2): el mar real varía más y la emergencia se atrasa."],
            aprendemos="La diferencia entre los dos años indica cuánto depende el resultado de que los modelos reproduzcan bien la variación natural.",
            palabras=[("Variabilidad natural de los modelos", "Variación típica de un año a otro en las simulaciones (√V)."),
                      ("Variabilidad natural observada", "Variabilidad natural de los modelos ajustado al nivel de ERSSTv5 (√V_corr)."),
                      ("V(t)", "Tamaño de la variación natural de los modelos alrededor del año t (varianza, en °C²)."),
                      ("Factor", "V_obs dividida entre V_mod: 0.69 en Niño 3.4 y 2.07 en Niño 1+2."),
                      ("V_corr (V reescalada)", "V(t) multiplicada por el factor."),
                      ("ERSSTv5", "Base de datos de temperatura del mar observada.")]),
    ),
    dict(
        kicker="Método · paso 5", titulo="Emergencia y detección: definición", fig=None,
        formal="""<p class="eq">TOE = min{t : |G(t)|/√V(t) &gt; κ}</p>
<ul><li>G(t): media de ΔT en los 45 pares modelo-escenario (ref. 1951–1980). √V(t): desviación estándar de la variabilidad interna; se repite con √V<sub>corr</sub>(t).</li></ul>
<p class="eq">Y(t) = a·W(t) + b + e(t), t ∈ [1951, T], T ≥ 1980<br>ToD = min{T₀ : p(T) &lt; 0.05 ∀ T ≥ T₀}</p>
<ul><li>Y: anomalía de la TSM (ref. 1951–1980). W: TSM de 30°S–30°N, suavizada con un polinomio de 4.º grado ajustado desde 1951 (sin Niños: solo el calentamiento forzado).</li>
<li>p(T): prueba t de una cola (a &gt; 0) con tamaño efectivo de muestra, que descuenta la autocorrelación (Bretherton et al. 1999).</li>
<li>T ≥ T₀ llega hasta el final de la serie: 2098 en los modelos y 2025 en ERSSTv5.</li>
<li>La regresión empieza en 1951 (Gopika et al. usan 1921), el mismo inicio que el TOE.</li></ul>""",
        basico="""<p>Son dos preguntas distintas:</p>
<ul><li><b>Emergencia (TOE)</b>: ¿desde qué año el calentamiento es más grande que la variación natural de un año?</li>
<li><b>Detección (ToD)</b>: ¿desde qué año estamos seguros de que la temperatura sube y no es casualidad?</li></ul>
<p>Con muchos años de datos se puede confirmar una subida pequeña, aunque todavía sea menor que el salto de un Niño. Aquí los dos se miden desde 1951.</p>""",
        cart=dict(
            muestra="La definición matemática de los dos tiempos que calcula el estudio.",
            leer=["TOE: el calentamiento se divide entre la variación natural; el TOE es el primer año en que el resultado supera κ (1 o 2).",
                  "ToD: se repite la regresión agregando un año cada vez; el ToD es el primer año desde el cual la pendiente es significativa y ya no deja de serlo.",
                  "No basta el primer año con p < 0.05: un Niño o una Niña puede hacer que la significancia aparezca y se pierda."],
            aprendemos="El TOE compara con la variación de un solo año, que casi no disminuye; el ToD usa todos los años acumulados, y con más datos la pendiente se estima con menos error.",
            palabras=[("Y(t)", "Anomalía de la temperatura del mar en la caja o punto, respecto de 1951–1980."),
                      ("W(t)", "Calentamiento tropical: temperatura media del mar entre 30°S y 30°N, suavizada."),
                      ("Pendiente (a)", "Cuánto sube la temperatura local por cada grado de calentamiento tropical."),
                      ("b", "Constante de la regresión (intercepto)."),
                      ("e(t)", "Residuo de la regresión: lo que la recta no explica en el año t."),
                      ("T y T₀", "T: último año usado en la regresión. T₀: año candidato a ToD."),
                      ("Valor p", "Probabilidad de obtener una pendiente así de grande solo por azar, si no hubiera tendencia."),
                      ("Una cola", "La prueba busca solo calentamiento, no enfriamiento.")]),
    ),
    dict(
        kicker="Resultados · Figura 1", titulo="La señal del calentamiento", fig="e4_01_senal_cajas.png",
        formal="""<ul>
<li>ΔT (ref. 1951–1980), media de los 15 modelos y de cada periodo, para SSP2-4.5 / 3-7.0 / 5-8.5:</li>
<li>2036–2065 (centrado en 2050): +1.5 / +1.6 / +1.8 °C en Niño 3.4 y +1.7 / +1.8 / +2.1 °C en Niño 1+2.</li>
<li>2070–2098: +2.2 / +2.9 / +3.5 °C en Niño 3.4 y +2.5 / +3.1 / +3.9 °C en Niño 1+2. Llega a 2098 porque es el último año común a los 15 modelos.</li>
<li>Hasta 2050 los escenarios casi no se separan (+1.5 a +1.8 °C en Niño 3.4).</li>
<li>ERSSTv5 (polinomio 1951–2025): +0.31 °C (Niño 3.4) y +0.73 °C (Niño 1+2) en 2025, frente a +0.8–1.0 °C de los modelos.</li>
</ul>""",
        basico="""<p>Los tres futuros calientan el mar; con más emisiones, más calor: en promedio de 2070–2098, hasta <b>3.5 °C</b> en Niño 3.4 y <b>3.9 °C</b> frente al Perú, respecto de 1951–1980.</p>
<p>La costa (Niño 1+2) se calienta más que el Pacífico central.</p>
<p>Ojo: el mar real se calentó <b>menos</b> que los modelos en las últimas décadas.</p>""",
        cart=dict(
            muestra="Cuánto se calienta el mar (respecto del promedio 1951–1980) en cada escenario, y lo observado.",
            leer=["Línea de color: media de los 15 modelos en cada escenario; sombra: rango del 80 % de los modelos.",
                  "Franja gris: el periodo de referencia (su promedio es el cero).",
                  "Línea negra fina: temperatura observada de cada año; negra discontinua: su curva suave."],
            aprendemos="El calentamiento es seguro y crece con las emisiones. Antes de 2050 el escenario casi no importa; después, mucho.",
            palabras=[("Media de modelos", "Promedio de los 15 modelos."),
                      ("p10–p90", "Rango donde cae el 80 % central de los modelos.")]),
    ),
    dict(
        kicker="Resultados · Figura 2", titulo="Incertidumbre total y sus fuentes", fig="e4_02_pluma_incertidumbre.png",
        formal="""<ul>
<li>Banda del 90 % alrededor de G(t), al estilo de Hawkins y Sutton (2011, Fig. 2).</li>
<li>Bordes en G ± 1.645·√V/F, G ± 1.645·(√V+√M)/F y G ± 1.645·√T, con F = (√V+√M+√S)/√T (su apéndice).</li>
<li>V es interanual (como Szabó y Szépszó: "yearly annual and seasonal means"), por eso la banda interna es ancha.</li>
<li>Punteado: borde de V con variabilidad natural observada.</li>
</ul>""",
        basico="""<p>La línea blanca es el calentamiento promedio. Las bandas son la duda:</p>
<ul><li><b>Amarillo</b>: un año puede ser Niño o Niña. Es la banda más grande hasta 2050.</li>
<li><b>Azul</b>: los modelos no coinciden.</li>
<li><b>Rojo</b>: no sabemos cuánto emitiremos; se abre después de 2060.</li></ul>""",
        cart=dict(
            muestra="El rango de temperaturas posibles para cada año futuro y qué parte de ese rango se debe a cada fuente de duda.",
            leer=["Línea blanca: calentamiento promedio de todos los modelos y escenarios.",
                  "Amarillo: variación natural; azul: diferencias entre modelos; rojo: diferencias entre escenarios.",
                  "Gris (antes de 2015): rango de los modelos en el pasado. Negro: lo observado."],
            aprendemos="Hasta mediados de siglo, la mayor duda sobre la temperatura de un año concreto es si será Niño o Niña. La duda por las emisiones solo crece al final del siglo.",
            palabras=[("Banda del 90 %", "Rango donde caería la temperatura 9 de cada 10 veces.")]),
    ),
    dict(
        kicker="Resultados · Figura 3", titulo="Fracción de la incertidumbre", fig="e4_03_fraccion_incertidumbre.png",
        formal="""<ul>
<li>Niño 3.4: fV = 91 % (2030), 83 % (2050), 46 % (2090); M nunca supera a V; S supera a M hacia 2092.</li>
<li>Niño 1+2: fV = 81 %, 65 %, 27 %; M supera a V hacia 2077; S supera a M hacia 2090.</li>
<li>Primer año: 1990 (V necesita 30 + 10 años desde 1951). Con la ref. 1951–1980, M no parte de cero: los modelos ya difieren en cuánto se calentaron.</li>
<li>Con la variabilidad natural observada cambian los tres porcentajes; M y S conservan su valor en °C². En Niño 1+2, V sigue siendo la mayor fuente hasta 2098.</li>
</ul>
<p>Porcentaje con variabilidad natural de los modelos / variabilidad natural observada:</p>
<table><tr><th></th><th>V</th><th>M</th><th>S</th></tr>
<tr><td>Niño 3.4, 2030</td><td>91 / 88</td><td>9 / 12</td><td>0.2 / 0.3</td></tr>
<tr><td>Niño 3.4, 2050</td><td>83 / 77</td><td>15 / 21</td><td>2 / 3</td></tr>
<tr><td>Niño 3.4, 2090</td><td>46 / 37</td><td>28 / 32</td><td>27 / 31</td></tr>
<tr><td>Niño 1+2, 2030</td><td>81 / 90</td><td>19 / 10</td><td>0.4 / 0.2</td></tr>
<tr><td>Niño 1+2, 2050</td><td>65 / 80</td><td>30 / 18</td><td>4 / 3</td></tr>
<tr><td>Niño 1+2, 2090</td><td>27 / 44</td><td>36 / 27</td><td>37 / 28</td></tr></table>""",
        basico="""<p>Es la misma información que la figura anterior, pero en <b>porcentajes</b> (la altura total siempre es 100 %).</p>
<p>El amarillo (Niños y Niñas) domina casi todo el siglo en el Pacífico central.</p>
<p>Frente al Perú, a fin de siglo pesa más la duda de los modelos (azul) y de las emisiones (rojo). Pero con la variabilidad natural observada, que es mayor, el amarillo sigue siendo el más grande: 44 % en 2090, en vez de 27 %.</p>""",
        cart=dict(
            muestra="Qué porcentaje de la duda total se debe a cada fuente, año por año.",
            leer=["El eje vertical va de 0 a 100 %. Cada color ocupa su porcentaje.",
                  "Izquierda: Niño 3.4. Derecha: Niño 1+2. Referencia 1951–1980.",
                  "Línea punteada: dónde estaría el borde del amarillo con la variabilidad natural observada."],
            aprendemos="En 2050 los Niños y las Niñas explican el 83 % de la duda en el Pacífico central y el 65 % frente al Perú.",
            palabras=[("Fracción", "Parte del total, en porcentaje.")]),
    ),
    dict(
        kicker="Resultados · Figura 4", titulo="Relación señal/incertidumbre y tiempo de emergencia", fig="e4_04_cociente_senal_ruido.png",
        formal="""<ul>
<li>Factor V<sub>obs</sub>/V<sub>mod</sub> = 0.69 en Niño 3.4 y 2.07 en Niño 1+2 (residuos 1951–2025).</li>
<li>TOE (κ = 1), ref. 1951–1980: Niño 3.4 2021 / 2015; Niño 1+2 2012 / 2021 (variabilidad natural de los modelos / variabilidad natural observada).</li>
<li>κ = 2: 2051 / 2041 y 2031 / 2047.</li>
<li>STN = G/√T supera 1 en 2022 (Niño 3.4) y 2013 (Niño 1+2); se estabiliza en 2.5–3.0.</li>
</ul>""",
        basico="""<p>La línea sube a medida que el calentamiento crece frente a la variación natural. Cuando cruza <b>1</b>, el calentamiento ya es tan grande como un Niño o Niña típico: eso es la <b>emergencia</b>.</p>
<ul><li>Pacífico central: entre <b>2015 y 2021</b>.</li>
<li>Frente al Perú: entre <b>2012 y 2021</b>.</li></ul>
<p>Es decir, respecto del clima de 1951–1980 la emergencia ya ocurrió según los modelos. Hay dos años porque los modelos no varían igual que el mar real.</p>""",
        cart=dict(
            muestra="Cuántas veces el calentamiento supera a la variación natural, año por año, y el año en que cruza los umbrales 1 y 2.",
            leer=["Línea azul: con la variabilidad natural de los modelos. Rosa discontinua: con la variabilidad natural observada.",
                  "Línea gris: usando toda la incertidumbre (también modelos y escenarios).",
                  "Líneas horizontales: κ = 1 (el calentamiento iguala a la variabilidad natural) y κ = 2 (lo duplica).",
                  "Puntos con año: el primer año en que cada línea cruza 1 o 2."],
            aprendemos="El año de emergencia depende de qué variabilidad natural se use. Frente al Perú, los modelos varían menos que el mar real, así que con la variabilidad natural observada la emergencia llega más tarde (2021 en vez de 2012).",
            palabras=[("Emergencia", "Cuando el calentamiento supera la variación natural típica de un año."),
                      ("Variabilidad natural observada", "Variabilidad natural de los modelos ajustado al nivel de ERSSTv5 (√V_corr).")]),
    ),
    dict(
        kicker="Resultados · Cuadro 4", titulo="TOE por estación del año", fig=None,
        formal="""<table><tr><th></th><th>Niño 3.4 κ=1</th><th>Niño 1+2 κ=1</th></tr>
<tr><td>Anual</td><td>2021 / 2015</td><td>2012 / 2021</td></tr>
<tr><td>DJF</td><td>2039 / 2034</td><td>2017 / 2021</td></tr>
<tr><td>MAM</td><td>2021 / 2010</td><td>2015 / 2027</td></tr>
<tr><td>JJA</td><td>2021 / 2015</td><td>2021 / 2029</td></tr>
<tr><td>SON</td><td>2041 / 2036</td><td>2019 / 2026</td></tr></table>
<p class="nota">Variabilidad natural de los modelos / variabilidad natural observada, ref. 1951–1980. Con κ = 1 los escenarios cambian el TOE en uno o dos años.</p>""",
        basico="""<p>No todas las estaciones emergen a la vez.</p>
<p>En el Pacífico central, el <b>verano (DJF)</b> y la <b>primavera (SON)</b> emergen unos 20 años después. El calentamiento es el mismo que en el resto del año, pero en esas estaciones los Niños llegan a su pico y la temperatura varía más.</p>
<p>Frente al Perú, todas las estaciones emergen entre 2015 y 2029.</p>""",
        cart=dict(
            muestra="El año de emergencia del promedio anual y de cada estación (trimestre), con las dos estimaciones de la variabilidad natural.",
            leer=["Cada fila es una estación; cada celda da dos años: con la variabilidad natural de los modelos y con la variabilidad natural observada.",
                  "Los mismos valores están en el Cuadro de TOE del informe."],
            aprendemos="El verano austral, la estación de los eventos El Niño, es la que más tarda en emerger en el Pacífico central.",
            palabras=[("DJF, MAM, JJA, SON", "Diciembre–febrero (verano), marzo–mayo (otoño), junio–agosto (invierno), septiembre–noviembre (primavera).")]),
    ),
    dict(
        kicker="Resultados · Figura 5", titulo="Mapa del tiempo de emergencia", fig="e4_05_mapas_toe.png",
        formal="""<ul>
<li>TOE del conjunto (κ = 1, ref. 1951–1980) en cada punto de grilla, con las dos estimaciones de la variabilidad natural.</li>
<li>La mitad del océano tropical emerge antes de 2001; en algunos puntos el TOE es 1990, el primer año con V (= 1990 o antes).</li>
<li>Más tardío en la franja ecuatorial de Niño 3.4 (2013–2029) y frente al norte de Chile (2030–2040): mayor variabilidad interna.</li>
<li>Costa del Perú: 2011–2016 (modelos) y 2016–2024 (variabilidad natural observada).</li>
<li>Diferencia (e, f): la variabilidad observada adelanta el TOE en el 65 % del océano (6 años en Niño 3.4) y lo atrasa en el Pacífico oriental (7 años en Niño 1+2, 5 frente al Perú).</li>
</ul>""",
        basico="""<p>Cada cuadradito del mapa tiene el color del año en que ese lugar del mar "emerge".</p>
<p>Los colores <b>azules</b> emergen antes; los <b>rojos</b>, después. Medido desde 1951–1980, casi todo el océano tropical ya emergió.</p>
<p>La franja del ecuador, donde nacen los Niños, es la que más tarda. Frente al Perú, el calentamiento emerge entre <b>2011 y 2016</b> con la variación de los modelos, y entre 2016 y 2024 con la del mar real.</p>
<p>El mapa de abajo resta los dos: en <b>azul</b>, donde la variación real hace que emerja antes; en <b>rojo</b>, después. Frente al Perú emerge unos 5 años más tarde.</p>""",
        cart=dict(
            muestra="El año de emergencia en cada punto del océano tropical (30°S–30°N), con un acercamiento a la costa del Perú.",
            leer=["El color indica el año (ver la barra de la derecha): azul, antes; rojo, después. La barra solo abarca los años que aparecen en el mapa.",
                  "Rectángulo negro: Niño 3.4. Rectángulo magenta: Niño 1+2.",
                  "Arriba: variabilidad natural de los modelos. Al medio: variabilidad natural observada. Abajo: diferencia en años (azul: antes; rojo: después; blanco: igual). Derecha: zoom de la costa del Perú.",
                  "Gris: tierra o lugares sin datos en alguno de los modelos."],
            aprendemos="Donde los Niños y las Niñas son más fuertes, el calentamiento tarda más en distinguirse.",
            palabras=[("Punto de grilla", "Cada cuadradito de 2° × 2° en que se divide el mapa.")]),
    ),
    dict(
        kicker="Resultados · Figura 6", titulo="Dónde domina cada fuente de incertidumbre", fig="e4_06_mapas_fracciones.png",
        formal="""<ul>
<li>2050: fV ≈ 80 % en la franja ecuatorial; lejos del ecuador fM = 34–61 %; V y M se reparten el dominio por mitades.</li>
<li>2090: M domina en el 52 % del área y S en el 42 %; V solo en la franja ecuatorial; frente a Perú y Chile, M (54 %).</li>
<li>Explica el patrón del mapa del TOE.</li>
</ul>""",
        basico="""<p>Tres mapas por año: cuánto pesa cada tipo de duda en cada lugar.</p>
<ul><li>En <b>2050</b>, en el ecuador manda la variación natural (naranja oscuro).</li>
<li>En <b>2090</b>, la duda de los modelos (azul) y la de las emisiones (rojo) se reparten el océano; frente al Perú y Chile manda la de los modelos.</li></ul>""",
        cart=dict(
            muestra="El porcentaje de la duda que se debe a cada fuente, en cada lugar, en 2050 y 2090.",
            leer=["Fila 1: variación natural (naranja). Fila 2: modelos (azul). Fila 3: escenarios (rojo).",
                  "Columna izquierda: 2050. Columna derecha: 2090. Color más intenso = mayor porcentaje.",
                  "Los mapas cubren toda la franja tropical (30°S–30°N), como los de Gopika et al."],
            aprendemos="Frente al Perú, los modelos todavía discrepan mucho sobre cuánto se calentará la zona de afloramiento: es una prioridad para mejorar los modelos.",
            palabras=[("Afloramiento", "Subida de agua fría profunda frente a la costa; los modelos la representan mal.")]),
    ),
    dict(
        kicker="Resultados · Cuadro 5", titulo="Tiempo de detección (ToD)", fig=None,
        formal="""<ul>
<li>Regresión Y = a·W + b en [1951, T], con T desde 1980 (al menos 30 años); W = TSM 30°S–30°N suavizada; n<sub>ef</sub> de Bretherton et al. (1999).</li>
<li>Como el TOE, con todos los modelos y escenarios: el ToD se calcula en cada uno de los 45 pares y se resume con la mediana y el rango p10–p90.</li>
<li>Mediana de los 45 pares: 2010 en las dos cajas; con datos hasta 2025 detecta el 93 % (Niño 3.4) y el 96 % (Niño 1+2).</li>
<li>ERSSTv5: no detectado en Niño 3.4 (p = 0.09 en 2025); 2023 en Niño 1+2 (p = 0.02).</li>
</ul>""",
        basico="""<p>La <b>detección</b> pregunta otra cosa: ¿la tendencia ya se puede medir con estadística?</p>
<p>En los modelos, sí: desde <b>2010</b>, casi a la vez que la emergencia con κ = 1.</p>
<p>En el mar real, con datos desde 1951: frente al Perú se detecta desde <b>2023</b>; en el Pacífico central <b>todavía no</b>, porque allí el mar real se calentó la tercera parte que los modelos.</p>""",
        cart=dict(
            muestra="El año desde el cual la tendencia de calentamiento es estadísticamente segura, con todos los modelos y escenarios juntos y en lo observado.",
            leer=["Modelos: año mediano de detección de los 45 pares (15 modelos × 3 escenarios) y entre paréntesis el rango del 10 al 90 %.",
                  "% en 2025: cuántos de los 45 pares ya detectan la tendencia con los datos hasta hoy.",
                  "ERSSTv5: detección en el mar real con datos de 1951 a 2025; 'no' = todavía no se detecta. p: valor p en 2025 (bajo 0.05 = significativo).",
                  "TOE: año de emergencia de todos los modelos (variabilidad natural de los modelos / variabilidad natural observada), para comparar."],
            aprendemos="Con la referencia 1951–1980 y κ = 1, detectar y emerger ocurren casi a la vez en los modelos. En el mar real, con datos desde 1951, la tendencia del Pacífico central todavía no se distingue de la variación natural; Gopika et al. (2024, Fig. 9a) también encuentran que en ERSST deja de detectarse si la regresión empieza después de 1950.",
            palabras=[("Significativo", "Que no se explica por azar (probabilidad menor al 5 %)."),
                      ("Regresión", "Ajuste de una recta para medir cómo cambia una variable con otra.")]),
    ),
    dict(
        kicker="Resultados · Figura 7", titulo="Mapas de detección y emergencia (disposición de Gopika Fig. 4)", fig="e4_07_mapas_tod.png",
        formal="""<ul>
<li>(a) Mediana del ToD de los 45 pares (regresión desde 1951): 1997–2012 en el 80 % del dominio.</li>
<li>(c) Mediana de la emergencia por modelo (κ = 1): misma época (mediana 2000); 2011–2027 en la franja ecuatorial.</li>
<li>Achurado: ≥ 80 % de los pares ya detectó/emergió en 2025 (casi todo el dominio).</li>
<li>(e) ERSSTv5: detección en el 95 % del área, pero no en la mayor parte de Niño 3.4; en el Pacífico sudeste solo en parte (2020–2025); frente al Perú, en la mitad del área, hacia 2015–2025.</li>
<li>La emergencia es la de este informe (señal desde 1951–1980, κ = 1), no el ToE de Gopika (S/N &gt; 1.6 sobre la regresión del ToD). ToD con regresión desde 1951.</li>
</ul>""",
        basico="""<p>Tres mapas:</p>
<ul><li>(a) Cuándo los modelos <b>detectan</b> el calentamiento: sobre todo entre 1997 y 2012.</li>
<li>(c) Cuándo <b>emerge</b>: en la misma época, sobre todo 1995–2015.</li>
<li>(e) Lo observado, con datos desde 1951.</li></ul>
<p>El achurado marca donde ya ocurrió en 2025 en la mayoría de los modelos.</p>""",
        cart=dict(
            muestra="En qué año se detecta (a) y en qué año emerge (c) el calentamiento en cada lugar, según los modelos, y la detección en el mar real (e).",
            leer=["El color es el año (barra de la derecha): verde, antes; rojo, después.",
                  "Achurado (rayas diagonales): al menos 8 de cada 10 modelos ya detectaron o emergieron en 2025.",
                  "Blanco (panel e): el mar real todavía no muestra una tendencia detectable con datos hasta 2025.",
                  "Columna derecha: acercamiento a la costa del Perú."],
            aprendemos="En los modelos, con la referencia 1951–1980, el calentamiento se detecta y emerge casi al mismo tiempo en todo el trópico. En el mar real, con datos desde 1951, se detecta en casi todo el trópico, pero todavía no en la mayor parte del Pacífico central ecuatorial, y frente al Perú y Chile solo en parte y en los últimos años.",
            palabras=[("Pares", "Combinación de un modelo con un escenario: 15 × 3 = 45.")]),
    ),
    dict(
        kicker="Resultados · Figura 8", titulo="Cómo se calculan emergencia y detección (como Gopika Fig. 2)", fig="e4_08_ilustracion_toe_tod.png",
        formal="""<ul>
<li>(a, c) Emergencia con los 15 modelos × 3 escenarios: G(t) del conjunto frente a ±√V(t) del conjunto → TOE 2021 / 2015 (Niño 3.4) y 2012 / 2021 (Niño 1+2), variabilidad natural de los modelos / variabilidad natural observada. Gris: p5–p95 de los 45 pares.</li>
<li>(b, d) Detección también con los 45 pares: el ToD es propio de cada serie, se calcula en cada par (regresión en [1951, T], significancia 1 − p) y se resume con la mediana → ToD 2010 en las dos cajas (p10–p90: 2001–2025 y 2001–2019).</li>
<li>(e) TOE del conjunto y (f) mediana del ToD de los 45 pares, misma escala.</li>
</ul>""",
        basico="""<p><b>Izquierda</b>, con todos los modelos: la curva negra (calentamiento promedio) tiene que salir de la banda celeste (variabilidad natural de los modelos). Pasa en 2021 en el Pacífico central y en 2012 frente al Perú; con la variabilidad natural observada (punteado), en 2015 y 2021.</p>
<p><b>Derecha</b>: la línea naranja es la "seguridad estadística". Al principio sube y baja con cada Niño; cuando pasa el 95 % y ya no baja, la tendencia está <b>detectada</b>. Se hace en cada uno de los 45 pares y se toma el año del medio: 2010 en el Pacífico central y frente al Perú.</p>
<p>Abajo: lo mismo en mapas. Con κ = 1 y la referencia 1951–1980, detectar y emerger ocurren en la misma época.</p>""",
        cart=dict(
            muestra="Paso a paso, cómo se obtienen el año de emergencia y el año de detección, los dos con todos los modelos.",
            leer=["Paneles a y c: rango de las temperaturas de los 45 pares (gris), calentamiento promedio (negro), variabilidad natural de los modelos (celeste) y variabilidad natural observada (punteado). Líneas verticales: emergencia con cada estimación de la variabilidad natural.",
                  "Paneles b y d: curva azul = calentamiento estimado con los datos hasta cada año (mediana de los 45 pares; celeste, su rango); naranja = seguridad estadística (eje derecho, de 0 a 1; mediana y sombra). Línea vertical naranja: detección mediana; sombra gris: rango de los pares (10–90 %).",
                  "Panel e: emergencia de todos los modelos; panel f: detección mediana de los 45 pares. Misma escala de colores.",
                  "El año de cada línea vertical está escrito junto a ella; las leyendas van debajo, una por columna."],
            aprendemos="Para detectar basta con que la tendencia desde 1951 sea clara; para emerger, el calentamiento desde 1951–1980 tiene que ser más grande que un Niño típico. Con κ = 1 las dos cosas pasan casi a la vez; con κ = 2, detectar llega décadas antes.",
            palabras=[("1 − p", "Seguridad estadística: cerca de 1 = casi seguro que la tendencia es real.")]),
    ),
    dict(
        kicker="Resultados · Figura 9", titulo="Detección frente a emergencia", fig="e4_09_histogramas_toe_tod.png",
        formal="""<ul>
<li>Histogramas de los 45 pares (TSM anual): ToD (a, c) y año de emergencia de cada modelo (b, d; κ = 1, ref. 1951–1980).</li>
<li>Mediana del ToD 2010 frente a una emergencia mediana de 2018 (Niño 3.4); 2010 frente a 2009 (Niño 1+2).</li>
<li>Par por par, κ = 1: Niño 3.4, 42/45 pares detectan antes, adelanto mediano 6 años; Niño 1+2, 27/45, 2 años. Con κ = 2: 45/45 en las dos cajas, 40 y 20 años.</li>
<li>Año de emergencia = definición de este informe, no el ToE de Gopika (S/N &gt; 1.6).</li>
</ul>""",
        basico="""<p>Cada barra cuenta cuántos de los 45 modelos-escenario detectan (naranja) o ven emerger (azul) el calentamiento en ese quinquenio.</p>
<p>Con κ = 1 las barras naranjas y azules están casi en el mismo lugar: medido desde 1951, demostrar que hay calentamiento y notarlo en un año cualquiera ocurre en la misma época.</p>
<p>En el Pacífico central la detección llega unos <b>6 años antes</b>; frente al Perú, unos 2 años. Con el umbral exigente (κ = 2) la detección se adelanta 20–40 años.</p>""",
        cart=dict(
            muestra="Cuándo se detecta y cuándo emerge el calentamiento en cada uno de los 45 modelos-escenario, en las dos cajas.",
            leer=["Izquierda (naranja): año de detección. Derecha (azul): año de emergencia. Arriba Niño 3.4, abajo Niño 1+2.",
                  "Cada barra = número de modelos-escenario en ese quinquenio; la línea gris es el porcentaje acumulado (eje derecho).",
                  "Líneas verticales: a la izquierda, la detección en el mar real (datos desde 1951); a la derecha, la emergencia con todos los modelos juntos (con la variabilidad natural de los modelos y con la observada)."],
            aprendemos="Cuánto se adelanta la detección depende del umbral de emergencia: con κ = 1 casi nada, con κ = 2 dos o tres décadas.",
            palabras=[("Quinquenio", "Periodo de cinco años."),
                      ("Porcentaje acumulado", "Qué parte de los 45 modelos-escenario ya detectó o ya emergió hasta ese año.")]),
    ),
    dict(
        kicker="Cierre", titulo="Conclusiones", fig=None,
        formal="""<ol>
<li><b>Fuentes</b>: V domina hasta mediados de siglo (83 % / 65 % en 2050); M crece y supera a V en Niño 1+2 desde 2077 con la variabilidad natural de los modelos (con la variabilidad natural observada, V sigue siendo la mayor hasta 2098); S pesa después de 2070.</li>
<li><b>STN</b>: &gt; 1 en 2022 (Niño 3.4) y 2013 (Niño 1+2); 2.5–3.0 a fin de siglo.</li>
<li><b>TOE (κ = 1, ref. 1951–1980)</b>: 2021 / 2015 (Niño 3.4) y 2012 / 2021 (Niño 1+2); κ = 2: 2051 / 2041 y 2031 / 2047. DJF y SON emergen unos 20 años después en Niño 3.4.</li>
<li><b>ToD</b> (desde 1951): 2010 en los modelos, casi a la vez que la emergencia con κ = 1; en ERSSTv5, 2023 en Niño 1+2 y todavía no en Niño 3.4 (p = 0.09).</li>
<li>Los TOE son los del calentamiento proyectado: ERSSTv5 se calentó mucho menos en Niño 3.4 (+0.3 frente a +0.9 °C desde 1951–1980), y la emergencia real podría llegar más tarde.</li>
</ol>""",
        basico="""<ul>
<li>La mayor duda sobre la temperatura de un año futuro, hasta 2050, es si será Niño o Niña.</li>
<li>Respecto del clima de 1951–1980, el calentamiento del mar <b>ya supera</b> la variación natural en los modelos: 2015–2021 en el Pacífico central y 2012–2021 frente al Perú.</li>
<li>En los modelos, la tendencia se detecta desde hace unos 15 años; en el mar real se detecta frente al Perú (2023) y todavía no en el Pacífico central.</li>
<li>El mar real se calentó menos que los modelos en el Pacífico central: si sigue así, la emergencia llegará más tarde.</li>
<li>Los modelos varían menos que el mar real frente al Perú; por eso damos siempre dos años.</li>
</ul>""",
        cart=dict(
            muestra="Las conclusiones principales del Entregable 4.",
            leer=["Cada conclusión responde una parte de la actividad d) del TdR."],
            aprendemos="El calentamiento del mar frente al Perú ya está ocurriendo, ya se puede medir en el mar real y, según los modelos, ya es mayor que la variación natural de un año respecto de 1951–1980.",
            palabras=[("Par de años", "El año de emergencia con la variación de los modelos y con la observada.")]),
    ),
    dict(
        kicker="Cierre", titulo="Limitaciones y recomendaciones de método", fig=None,
        formal="""<p><b>Limitaciones</b></p>
<ul><li>Un miembro por modelo: V estimada con residuos del polinomio.</li>
<li>Referencia 1951–1980: el TOE sale antes que con una referencia reciente. ToD desde 1951: menos años que Gopika (1921), detección más tardía.</li>
<li>Variabilidad natural de Niño 1+2 subestimada por los modelos; reescalado constante en el tiempo.</li>
<li>Calentamiento observado menor que el simulado en el Pacífico oriental.</li>
<li>Sin prueba de significancia en el TOE (como Szabó y Szépszó); solo TSM.</li></ul>
<p><b>Recomendaciones</b></p>
<ul><li>Reportar el TOE como rango entre la variabilidad natural de los modelos y la variabilidad natural observada, para cada umbral (κ = 1 y κ = 2); en Niño 1+2, dar prioridad al año con variabilidad natural observada (2021 con κ = 1), porque los modelos tienen menos de la mitad de la varianza de ERSSTv5 y su TOE (2012) sale demasiado temprano. Indicar siempre la referencia (1951–1980).</li>
<li>Distinguir detección y emergencia; repetir con grandes conjuntos de miembros.</li></ul>""",
        basico="""<p><b>Qué hay que tener en cuenta</b></p>
<ul><li>Los modelos no son perfectos frente al Perú: varían menos que el mar real.</li>
<li>El mar real se calentó menos de lo que dicen los modelos; si sigue así, la emergencia llegaría más tarde.</li></ul>
<p><b>Qué recomendamos</b></p>
<ul><li>Comunicar un <b>rango de años</b>, no un año único.</li>
<li>Frente al Perú, confiar más en el año calculado con la variabilidad natural observada (2021) que en el de los modelos (2012), porque los modelos varían muy poco ahí.</li>
<li>Explicar la diferencia entre "ya se detecta" y "ya emergió".</li></ul>""",
        cart=dict(
            muestra="Qué limita los resultados y qué se recomienda para usarlos.",
            leer=["Las limitaciones dicen cuánto confiar en cada resultado; las recomendaciones, cómo comunicarlo."],
            aprendemos="Los resultados son útiles para planificar, siempre que se presenten como rangos y se explique su incertidumbre.",
            palabras=[("Miembro", "Una corrida de un modelo; varios miembros del mismo modelo permiten medir mejor la variación natural.")]),
    ),
    dict(
        kicker="Actividad e) del TdR", titulo="Estudio técnico final: productos y recomendaciones", fig=None,
        formal="""<p>La actividad e) pide integrar la documentación metodológica, las bases de datos procesadas, los scripts reproducibles, las figuras, tablas y resultados, con conclusiones y recomendaciones.</p>
<ul><li><b>Estudio final</b>: responde a las actividades a) a e) con los resultados de los cuatro entregables.</li>
<li><b>Documento técnico</b>: código, bases de datos, decisiones de método y pasos para reproducir los resultados.</li></ul>
<p><b>Otras recomendaciones del estudio final</b></p>
<ul><li>Partir de los 15 modelos seleccionados y revisar su desempeño en la costa: varios simulan un Niño costero débil.</li>
<li>Ampliar a varios miembros por modelo.</li>
<li>Mantener el código y actualizarlo con nuevos modelos, escenarios y años observados.</li></ul>""",
        basico="""<p>Además de este informe, se entrega un estudio que reúne todo el trabajo y un manual técnico para repetirlo.</p>
<ul><li>El calentamiento de fondo es seguro; el cambio de los eventos El Niño es más incierto. Conviene comunicarlos por separado.</li>
<li>Los índices deben descontar el calentamiento de fondo. Si no, a fin de siglo parecería que siempre hay El Niño.</li>
<li>Este estudio solo mira la temperatura del mar. Para hablar de lluvias e impactos hay que extenderlo a la atmósfera.</li></ul>""",
        cart=dict(
            muestra="Con qué productos se cumple la actividad e) y qué se recomienda al SENAMHI.",
            leer=["Izquierda: lo que se entrega. Derecha: las recomendaciones principales; la lista completa está en el Estudio final."],
            aprendemos="El siguiente paso es aplicar la misma cadena (selección, proyección, partición y TOE) a la lluvia de la costa norte y a los vientos, que son los que llevan los impactos.",
            palabras=[("ICEN", "Índice Costero El Niño, calculado en la región Niño 1+2."),
                      ("RONI", "Índice ONI relativo: descuenta el calentamiento medio del trópico."),
                      ("Base móvil", "Promedio de referencia que se actualiza con el tiempo.")]),
    ),
]


# ----------------------------------------------------------------------
# Texto de cada diapositiva (lo que se proyecta): breve, como en una
# presentacion normal. Las explicaciones formal y basica de DIAPOS van
# solo en las cartillas. Mismo orden que DIAPOS.
# ----------------------------------------------------------------------
CONTENIDO = [
    # 1 portada
    """<ul class="lista-portada">
<li>Partición de la incertidumbre: variabilidad interna, modelo y escenario</li>
<li>Relación señal/incertidumbre y tiempo de emergencia (TOE)</li>
<li>Tiempo de detección (ToD)</li>
<li>15 modelos CMIP6 · SSP2-4.5, SSP3-7.0, SSP5-8.5 · ERSSTv5</li></ul>""",
    # 2 alcance
    """<ul>
<li><b>Actividad d)</b>: fuentes de incertidumbre, relación señal/incertidumbre total y TOE de la TSM en Niño 3.4 y Niño 1+2.</li>
<li><b>Actividad e)</b>: estudio técnico final (documento aparte).</li>
<li>TSM anual y por trimestre (DJF, MAM, JJA, SON), en las dos cajas y en mapas de 30°S–30°N.</li>
<li>Dos métodos elegidos en el E1:
<ul><li><b>Emergencia</b> (Szabó y Szépszó 2016): ¿cuándo la señal supera la variabilidad natural?</li>
<li><b>Detección</b> (Gopika et al. 2024): ¿cuándo la tendencia es estadísticamente significativa?</li></ul></li></ul>""",
    # 3 datos
    """<ul>
<li>15 modelos seleccionados en el E2 × 3 escenarios = <b>45 pares</b>.</li>
<li>Periodo común a todos: <b>1901–2098</b>; ajuste de la señal en 1951–2098.</li>
<li>Mapas solo donde los 15 modelos y ERSSTv5 tienen océano (3759 puntos).</li>
<li>Referencia: <b>1951–1980</b>; la regresión del ToD también empieza en 1951.</li></ul>""",
    # 4 metodo senal
    """<p class="eq">X(t) = T̄ + ΔT(t) + ε(t)</p>
<ul>
<li><b>X(t)</b>: TSM del año t (°C), de un modelo y un escenario.</li>
<li><b>T̄</b>: promedio del polinomio en la referencia (1951–1980); es un valor fijo.</li>
<li><b>ΔT(t)</b>, la <b>señal</b>: cuánto cambió el polinomio respecto de T̄.</li>
<li><b>ε(t)</b>, el residuo: TSM menos polinomio; es la variabilidad interna (El Niño, La Niña). Su tamaño típico, √V, es la <b>variabilidad natural</b> (en la literatura, ruido).</li></ul>
<p class="nota">T̄ + ΔT(t) es el polinomio de 4.º grado ajustado a la TSM en 1951–2098. Se aplica a la TSM anual, a cada trimestre y a cada punto de grilla.</p>""",
    # 5 tres fuentes
    """<table><tr><th>Fuente</th><th>Qué mide</th></tr>
<tr><td><b>V</b> · variabilidad interna</td><td>Varianza de los residuos ε en los 30 años previos</td></tr>
<tr><td><b>M</b> · modelo</td><td>Diferencias entre modelos con el mismo escenario</td></tr>
<tr><td><b>S</b> · escenario</td><td>Diferencias entre escenarios del promedio de los modelos</td></tr></table>
<p class="eq">T = V + M + S &nbsp;·&nbsp; STN = G/√T &nbsp;·&nbsp; TOE = primer año con |G|/√V &gt; κ</p>
<ul><li>κ = 1 (Szabó y Szépszó) y κ = 2 (Hawkins y Sutton 2012).</li>
<li>El TOE se da con la variabilidad natural de los modelos y con la variabilidad natural observada.</li></ul>""",
    # 6a por que una variabilidad natural observada
    """<ul>
<li>El TOE compara la señal con la <b>variabilidad natural</b> √V de los modelos.</li>
<li>El E2 mostró que los modelos no reproducen la variabilidad observada:
<ul><li><b>Niño 3.4</b>: varían <b>más</b> que el mar real → el TOE se atrasa.</li>
<li><b>Niño 1+2</b>: varían <b>menos de la mitad</b> → el TOE se adelanta.</li></ul></li>
<li>Hawkins y Sutton (2012): ¿qué variabilidad usar para el ToE? Donde los modelos varían de más, sale más tarde que con la observada.</li>
<li>Por eso el TOE se repite con la variabilidad natural al nivel de <b>ERSSTv5</b> (única prueba de sensibilidad).</li></ul>""",
    # 6 variabilidad natural observada: V reescalada
    """<ul><li><b>V(t)</b>: variabilidad interna de los modelos en el año t; varianza de los residuos ε de los 30 años previos.</li>
<li><b>V<sub>mod</sub></b> y <b>V<sub>obs</sub></b>: varianza de los residuos en 1951–2025, en los modelos y en ERSSTv5.</li>
<li><b>Factor</b> = V<sub>obs</sub> / V<sub>mod</sub>: si es menor que 1, los modelos varían más que el mar real; si es mayor que 1, varían menos.</li></ul>
<p class="eq">V<sub>corr</sub>(t) = V(t) · Factor &nbsp;&nbsp;→&nbsp;&nbsp; Variabilidad natural observada = √V<sub>corr</sub>(t)</p>
<p class="nota">Se reescala V(t), en vez de usar V<sub>obs</sub> sola, porque las observaciones no tienen futuro: así se conserva la evolución de V(t). La señal G no cambia. En las figuras siguientes aparece como línea punteada.</p>
<table><tr><th>TSM anual</th><th>V<sub>obs</sub> / V<sub>mod</sub> (°C²)</th><th>Factor</th><th>Variabilidad natural en 2025: √V → √V<sub>corr</sub></th></tr>
<tr><td>Niño&nbsp;3.4</td><td>0.38 / 0.55</td><td><b>0.69</b></td><td>0.75 → 0.62 °C (baja)</td></tr>
<tr><td>Niño&nbsp;1+2</td><td>0.65 / 0.31</td><td><b>2.07</b></td><td>0.55 → 0.79 °C (sube)</td></tr></table>""",
    # 7 definiciones de TOE y ToD
    """<div class="dos-col con-pie"><div><p><b>Emergencia (TOE)</b></p>
<p class="eq una">TOE = min{t : |G(t)|/√V(t) &gt; κ}</p>
<ul><li><b>G</b>: calentamiento medio de los 45 pares.</li>
<li><b>√V</b>: desviación estándar de la variabilidad interna.</li>
<li>Primer año en que la señal supera κ veces la variabilidad natural (κ = 1 o 2).</li></ul></div>
<div><p><b>Detección (ToD)</b></p>
<p class="eq una">Y(t) = a·W(t) + b + e(t), t = 1951…T<br>ToD = min{T₀ : p(T) &lt; 0.05 ∀ T ≥ T₀}</p>
<ul><li><b>Y</b>: anomalía de TSM; <b>W</b>: calentamiento tropical.</li>
<li><b>p(T)</b>: valor p de la pendiente a, con datos hasta T.</li>
<li>Primer año desde el cual la pendiente es siempre significativa.</li></ul></div></div>
<div class="pie"><b>Símbolos del ToD.</b> <b>Y(t)</b>: anomalía de TSM de la caja o punto (ref. 1951–1980). <b>W(t)</b>: TSM media de 30°S–30°N, suavizada con un polinomio de 4.º grado desde 1951.
<b>a</b>: pendiente, °C locales por cada °C de calentamiento tropical. <b>b</b>: constante (intercepto). <b>e(t)</b>: residuo de la regresión.
<b>T</b>: último año usado en la regresión; avanza de uno en uno hasta 2098 (modelos) o 2025 (ERSSTv5). <b>T₀</b>: año candidato a ToD.
<b>p(T)</b>: valor p de la prueba t de una cola (a &gt; 0), corregida por autocorrelación. <b>∀ T ≥ T₀</b>: para todos los años desde T₀ hasta el final.</div>""",
    # fig 1
    """<ul>
<li>Calentamiento medio del periodo (°C), media de 15 modelos, ref. 1951–1980:
<table><tr><th>SSP</th><th>2-4.5</th><th>3-7.0</th><th>5-8.5</th></tr>
<tr><th colspan="4">2036–2065 (centrado en 2050)</th></tr>
<tr><td>Niño 3.4</td><td>+1.5</td><td>+1.6</td><td>+1.8</td></tr>
<tr><td>Niño 1+2</td><td>+1.7</td><td>+1.8</td><td>+2.1</td></tr>
<tr><th colspan="4">2070–2098 (fin de siglo)</th></tr>
<tr><td>Niño 3.4</td><td>+2.2</td><td>+2.9</td><td>+3.5</td></tr>
<tr><td>Niño 1+2</td><td>+2.5</td><td>+3.1</td><td>+3.9</td></tr></table></li>
<li>Hasta 2050 los escenarios casi no se distinguen.</li>
<li>ERSSTv5 se calentó menos que los modelos, sobre todo en Niño 3.4.</li></ul>""",
    # 7 fig 2
    """<ul>
<li>Banda del 90 % alrededor de la media del conjunto, al estilo de Hawkins y Sutton (2011).</li>
<li><b>Variabilidad interna</b> (amarillo): la mayor fuente hasta mediados de siglo.</li>
<li><b>Modelo</b> (azul): crece con el tiempo.</li>
<li><b>Escenario</b> (rojo): se abre después de 2060.</li>
<li>Punteado: variabilidad interna con la variabilidad natural observada.</li></ul>""",
    # 8 fig 3
    """<table><tr><th>Variabilidad interna</th><th>2030</th><th>2050</th><th>2090</th></tr>
<tr><td>Niño 3.4</td><td>91 %</td><td>83 %</td><td>46 %</td></tr>
<tr><td>Niño 1+2</td><td>81 %</td><td>65 %</td><td>27 %</td></tr></table>
<ul>
<li>Niño 3.4: la variabilidad interna domina casi todo el siglo.</li>
<li>Niño 1+2: el modelo la supera desde 2077 y el escenario supera al modelo desde 2090.</li>
<li>Con el <b>variabilidad natural observada</b> (punteado), en Niño 1+2 la variabilidad interna sigue siendo la mayor fuente: 44 % en 2090, en vez de 27 %.</li></ul>""",
    # 9 fig 4
    """<table><tr><th>TOE</th><th>Niño 3.4</th><th>Niño 1+2</th></tr>
<tr><td>κ = 1</td><td><b>2021 / 2015</b></td><td><b>2012 / 2021</b></td></tr>
<tr><td>κ = 2</td><td>2051 / 2041</td><td>2031 / 2047</td></tr></table>
<p class="nota">Variabilidad natural de los modelos / variabilidad natural observada · ref. 1951–1980</p>
<ul>
<li><b>Azul</b>: señal dividida por la variabilidad natural de los modelos.</li>
<li><b>Rosa</b>: dividida por la variabilidad natural observada (√V<sub>corr</sub>), que es menor en Niño 3.4 y mayor en Niño 1+2.</li>
<li><b>Gris</b>: STN, dividida por la incertidumbre total; supera 1 en 2022 (Niño 3.4) y 2013 (Niño 1+2).</li>
<li><b>Horizontales</b>: κ = 1 y 2; el cruce es el TOE.</li></ul>""",
    # 10 fig 5
    """<table><tr><th>TOE κ = 1</th><th>Niño 3.4</th><th>Niño 1+2</th></tr>
<tr><td>Anual</td><td>2021 / 2015</td><td>2012 / 2021</td></tr>
<tr><td>DJF</td><td>2039 / 2034</td><td>2017 / 2021</td></tr>
<tr><td>MAM</td><td>2021 / 2010</td><td>2015 / 2027</td></tr>
<tr><td>JJA</td><td>2021 / 2015</td><td>2021 / 2029</td></tr>
<tr><td>SON</td><td>2041 / 2036</td><td>2019 / 2026</td></tr></table>
<ul><li><b>Niño 3.4, DJF y SON</b>: emergen unos 20 años después que la TSM anual (2039 y 2041, frente a 2021). Se calientan casi lo mismo, pero varían más de un año a otro, porque es la época de El Niño y La Niña.</li>
<li><b>La referencia pesa</b>: medido desde 1951–1980, el TOE incluye el calentamiento ya ocurrido; con una referencia reciente saldría más tarde.</li></ul>""",
    # 11 fig 6
    """<ul>
<li>Medido desde 1951–1980, la mitad del océano tropical emerge <b>antes de 2001</b>.</li>
<li>Más tarde en la franja ecuatorial (2013–2029) y frente al norte de Chile (2030–2040).</li>
<li>Costa del Perú: <b>2011–2016</b> con la variabilidad natural de los modelos; 2016–2024 con la variabilidad natural observada.</li>
<li><b>Variabilidad natural observada</b>: √V<sub>corr</sub>, con el factor calculado en cada punto del mapa.</li></ul>""",
    # 12 fig 7
    """<ul>
<li><b>2050</b>: la variabilidad interna explica cerca del 80 % en la franja ecuatorial.</li>
<li><b>2090</b>: domina el modelo en el 52 % del área y el escenario en el 42 %.</li>
<li>La variabilidad interna sigue siendo la mayor en la franja ecuatorial; frente a Perú y Chile domina el modelo.</li>
<li>Explica el patrón del mapa del TOE.</li></ul>""",
    # ToD (Cuadro 5)
    """<table><tr><th>TSM anual</th><th>Modelos: mediana (p10–p90)</th><th>% en 2025</th><th>ERSSTv5</th><th>p en 2025</th><th>TOE</th></tr>
<tr><td>Niño 3.4</td><td><b>2010</b> (2001–2025)</td><td>93 %</td><td>no</td><td>0.09</td><td>2021 / 2015</td></tr>
<tr><td>Niño 1+2</td><td><b>2010</b> (2001–2019)</td><td>96 %</td><td>2023</td><td>0.01</td><td>2012 / 2021</td></tr></table>
<ul>
<li>Regresión de la TSM sobre el calentamiento tropical W(t), desde 1951, en cada uno de los 45 pares y en ERSSTv5.</li>
<li>En los modelos la tendencia se detecta casi a la vez que la emergencia con κ = 1.</li>
<li>En ERSSTv5 se detecta en Niño 1+2 (2023) y <b>todavía no</b> en Niño 3.4, que se calentó la tercera parte que los modelos.</li>
<li>Por trimestre, Niño 3.4 detecta entre 2011 y 2022 (medianas); DJF y SON son los más tardíos y dispersos.</li></ul>""",
    # 15 fig 9
    """<ul>
<li>Detección en los modelos (desde 1951): 1997–2012 en casi todo el dominio.</li>
<li>Emergencia (κ = 1): en la misma época; 2011–2027 en la franja ecuatorial.</li>
<li>ERSSTv5: detectado en el 95 % del área, pero no en la mayor parte de Niño 3.4.</li>
<li>Achurado: al menos el 80 % de los pares ya detectó o emergió en 2025.</li>
<li>La emergencia es la de este informe (desde 1951–1980, κ = 1), no el ToE de Gopika.</li></ul>""",
    # 16 fig 10
    """<ul>
<li><b>Emergencia</b> (a, c), 15 modelos × 3 escenarios: la señal sale de la banda ±√V → <b>2021 / 2015</b> y <b>2012 / 2021</b>.</li>
<li><b>Detección</b> (b, d), 45 pares, regresión desde 1951: la significancia supera el 95 % y ya no baja; mediana de los pares → 2010 en las dos cajas (p10–p90: 2001–2025 y 2001–2019).</li>
<li>(e) TOE del conjunto y (f) mediana del ToD, con la misma escala.</li></ul>""",
    # 17 figs 11-12
    """<ul>
<li>Con κ = 1, detección y emergencia casi coinciden (ref. 1951–1980, ToD desde 1951).</li>
<li><b>Niño 3.4</b>: detecta antes en 42 de 45 pares; adelanto mediano de 6 años (κ = 1) y 40 años (κ = 2, en los 45).</li>
<li><b>Niño 1+2</b>: 27 de 45 pares; adelanto de 2 años (κ = 1) y 20 años (κ = 2, en los 45).</li>
<li>Detectar no es lo mismo que emerger: el umbral κ decide cuánto se separan.</li></ul>""",
    # 20 conclusiones
    """<ol>
<li>La variabilidad interna domina la incertidumbre hasta mediados de siglo (83 % y 65 % en 2050).</li>
<li>Emergencia (κ = 1, ref. 1951–1980): <b>2015–2021</b> en Niño 3.4 y <b>2012–2021</b> en Niño 1+2; con κ = 2, 2041–2051 y 2031–2047.</li>
<li>DJF y SON emergen unos 20 años después en Niño 3.4.</li>
<li>En los modelos, la tendencia se detecta en 2010, casi a la vez que la emergencia con κ = 1; en ERSSTv5 se detecta en Niño 1+2 (2023) y todavía no en Niño 3.4.</li>
<li>Los años de emergencia suponen que el océano se calienta como en los modelos. Hasta 2025, Niño 3.4 real se calentó mucho menos (+0.3 °C frente a +0.9 °C desde 1951–1980); si la diferencia se mantiene, la emergencia real llegaría más tarde.</li></ol>""",
    # 21 limitaciones
    """<div class="dos-col"><div><p><b>Limitaciones</b></p><ul>
<li>Un miembro por modelo.</li>
<li>Referencia 1951–1980 y ToD desde 1951: decisiones del estudio, no de los artículos.</li>
<li>Los modelos subestiman la variabilidad de Niño 1+2.</li>
<li>El calentamiento observado es menor que el simulado.</li>
<li>Solo TSM.</li></ul></div>
<div><p><b>Recomendaciones</b></p><ul>
<li>Dar el TOE como rango, no como un solo año: con las dos estimaciones de la variabilidad natural (modelos y observado), para cada umbral (κ = 1 y κ = 2).</li>
<li>En Niño 1+2, dar prioridad al TOE con variabilidad natural observada (2021, no 2012): los modelos varían menos que el mar real.</li>
<li>Distinguir detección de emergencia.</li>
<li>Repetir el análisis con grandes conjuntos de miembros.</li></ul></div></div>""",
    # actividad e
    """<div class="dos-col"><div><p><b>Productos</b></p><ul>
<li><b>Estudio final</b>: resultados de los cuatro entregables.</li>
<li><b>Documento técnico</b>: método, código y datos.</li>
<li>Scripts reproducibles.</li>
<li>Bases de datos procesadas, figuras y tablas.</li></ul></div>
<div><p><b>Recomendaciones al SENAMHI</b></p><ul>
<li>Vigilar con índices de base móvil o relativos (ICEN, RONI).</li>
<li>Comunicar por separado el calentamiento de fondo y los eventos.</li>
<li>Extender el análisis a la lluvia y los vientos.</li></ul></div></div>""",
]
assert len(CONTENIDO) == len(DIAPOS), (len(CONTENIDO), len(DIAPOS))


def img64(nombre):
    data = (FIG / nombre).read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode()


CSS_COMUN = """
:root{--bg:#f4f7fa;--fg:#12232e;--panel:#fff;--panel2:#eef3f7;--accent:#0f6e8c;--accent2:#c9622a;
--muted:#54697a;--border:#d5e0e8;--formal:#0f6e8c;--basico:#c9622a;}
:root[data-theme="dark"]{--bg:#0b141c;--fg:#e7eef4;--panel:#101d27;--panel2:#16242f;--accent:#5cc3e8;--accent2:#f0975c;
--muted:#8fa5b6;--border:#223140;--formal:#5cc3e8;--basico:#f0975c;}
*{box-sizing:border-box;}
body{margin:0;background:var(--bg);color:var(--fg);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;}
code{font-family:ui-monospace,Menlo,Consolas,monospace;background:var(--panel2);padding:.05em .35em;border-radius:4px;font-size:.92em;}
table{border-collapse:collapse;width:100%;margin:.3em 0;}
th,td{border:1px solid var(--border);padding:.25em .5em;text-align:left;}
th{background:var(--panel2);color:var(--accent);}
.eq{font-family:"Cambria Math","STIX Two Math",Georgia,serif;background:var(--panel2);padding:.35em .6em;border-radius:6px;text-align:center;}
.nota{color:var(--muted);font-size:.9em;}
"""

CSS_DECK = CSS_COMUN + """
html,body{height:100%;overflow:hidden;}
.slide{position:absolute;inset:0;display:none;flex-direction:column;padding:2.2vh 3.5vw 6vh;}
.slide.active{display:flex;}
.kicker{font-size:.85rem;text-transform:uppercase;letter-spacing:.09em;color:var(--accent2);font-weight:700;margin:0;}
h1{font-size:clamp(1.3rem,2.3vw,2rem);color:var(--accent);margin:.15em 0 .4em;line-height:1.15;}
.cuerpo{flex:1 1 auto;display:grid;grid-template-columns:minmax(0,1.75fr) minmax(0,1fr);gap:1.4rem;min-height:0;align-items:center;}
#tema{position:fixed;top:1.6vh;right:1.6vw;z-index:20;background:var(--panel);color:var(--fg);border:1px solid var(--border);
border-radius:999px;padding:.35em .9em;font:inherit;font-size:.85rem;cursor:pointer;opacity:.85;}
#tema:hover{opacity:1;border-color:var(--accent);}
.sinfig .cuerpo{grid-template-columns:1fr;max-width:min(1500px,80vw);width:100%;margin:0 auto;align-items:center;}
.figura{display:flex;justify-content:center;align-items:center;min-height:0;height:100%;}
.figura img{max-width:100%;max-height:78vh;object-fit:contain;background:#fff;border:1px solid var(--border);border-radius:8px;cursor:zoom-in;}
.texto{font-size:clamp(.9rem,1.3vw,1.25rem);line-height:1.45;overflow-y:auto;max-height:80vh;}
.sinfig .texto{font-size:clamp(1.1rem,min(2.1vw,3.7vh),2.6rem);}
.abajo .cuerpo{display:flex;flex-direction:column;align-items:stretch;gap:1.2vh;}
.abajo .figura{flex:1 1 0;height:auto;}
.abajo .figura img{max-height:100%;}
.abajo .texto{flex:0 0 auto;max-height:30vh;font-size:clamp(.85rem,min(1.25vw,2.2vh),1.5rem);line-height:1.35;}
.abajo .texto ul{columns:2;column-gap:2.5em;margin:0;} .abajo .texto li{break-inside:avoid;margin-bottom:.3em;}
.texto ul,.texto ol{padding-left:1.2em;margin:.2em 0;} .texto li{margin-bottom:.45em;} .texto p{margin:.4em 0;}
.texto li::marker{color:var(--accent2);}
.texto table{font-size:.92em;}
.pie{position:absolute;left:3.5vw;right:3.5vw;bottom:6.5vh;border-top:1px solid var(--border);padding-top:.5em;
color:var(--muted);font-size:clamp(.8rem,min(1.15vw,2.05vh),1.4rem);line-height:1.4;} .pie b{color:var(--fg);}
.con-pie{margin-bottom:12vh;}
.eq.una{white-space:nowrap;font-size:.86em;}
.dos-col{display:grid;grid-template-columns:1fr 1fr;gap:2rem;}
.lista-portada{list-style:none;padding:0 !important;text-align:center;color:var(--muted);}
.portada{justify-content:center;}
.portada .cuerpo{flex:0 0 auto;}
.portada h1{font-size:clamp(1.7rem,3.2vw,2.7rem);text-align:center;}
.portada .kicker{text-align:center;}
.portada .autor{text-align:center;color:var(--muted);margin-bottom:2vh;}
.footer{position:fixed;bottom:0;left:0;right:0;display:flex;justify-content:space-between;padding:.4em 1.2em;
font-size:.75rem;color:var(--muted);border-top:1px solid var(--border);background:var(--bg);z-index:5;}
.progress{position:fixed;top:0;left:0;height:4px;background:var(--accent);transition:width .25s;z-index:6;}
.nav{position:fixed;top:50%;transform:translateY(-50%);background:var(--panel);border:1px solid var(--border);color:var(--fg);
width:36px;height:36px;border-radius:50%;cursor:pointer;z-index:6;font-size:1.05rem;}
#prev{left:8px;} #next{right:8px;}
#zoom{position:fixed;inset:0;background:rgba(0,0,0,.85);display:none;align-items:center;justify-content:center;z-index:10;cursor:zoom-out;}
#zoom img{max-width:96vw;max-height:94vh;background:#fff;border-radius:6px;}
@media print{html,body{overflow:visible;height:auto;} .slide{position:relative;display:flex;page-break-after:always;height:100vh;}
.footer,.nav,.progress,#tema{display:none;}}
"""

JS_DECK = """
const s=[...document.querySelectorAll('.slide')];let i=0;
const bar=document.querySelector('.progress'),num=document.getElementById('num');
function ir(k){i=Math.max(0,Math.min(s.length-1,k));s.forEach((e,j)=>e.classList.toggle('active',j===i));
bar.style.width=(100*(i+1)/s.length)+'%';num.textContent=(i+1)+' / '+s.length;location.hash=i+1;}
const raiz=document.documentElement,bt=document.getElementById('tema');
function poner(t){raiz.dataset.theme=t;bt.textContent=t==='dark'?'☀ Claro':'☾ Oscuro';try{localStorage.setItem('tema_e4',t);}catch(e){}}
function cambiarTema(){poner(raiz.dataset.theme==='dark'?'light':'dark');}
let previo='light';try{previo=localStorage.getItem('tema_e4')||'light';}catch(e){}
poner(previo);bt.onclick=()=>{cambiarTema();bt.blur();};
document.getElementById('prev').onclick=()=>ir(i-1);document.getElementById('next').onclick=()=>ir(i+1);
document.addEventListener('keydown',e=>{if(document.getElementById('zoom').style.display==='flex'){if(e.key==='Escape')cerrar();return;}
if(['ArrowRight','PageDown',' '].includes(e.key)){e.preventDefault();ir(i+1);}
if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();ir(i-1);}
if(e.key==='Home')ir(0);if(e.key==='End')ir(s.length-1);
if(e.key==='f'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();}
if(e.key==='t')cambiarTema();});
const z=document.getElementById('zoom');function cerrar(){z.style.display='none';}
document.querySelectorAll('.figura img').forEach(im=>im.onclick=()=>{z.querySelector('img').src=im.src;z.style.display='flex';});
z.onclick=cerrar;
ir((parseInt(location.hash.slice(1))||1)-1);
"""


# Figuras cuya diapositiva lleva la figura a todo el ancho y el texto debajo,
# en dos columnas: figuras apaisadas.
TEXTO_ABAJO = {"e4_A01_series_modelos.png", "e4_02_pluma_incertidumbre.png", "e4_05_mapas_toe.png",
               "e4_06_mapas_fracciones.png", "e4_A06_ruido_observado.png", "e4_09_histogramas_toe_tod.png"}


def diapositiva(n, d, texto):
    clases = ["slide"] + (["portada"] if d.get("portada") else []) + ([] if d["fig"] else ["sinfig"])
    if d["fig"] in TEXTO_ABAJO:
        clases.append("abajo")
    fig = (f'<div class="figura"><img src="{img64(d["fig"])}" alt="{html.escape(d["titulo"])}"></div>'
           if d["fig"] else "")
    autor = ('<p class="autor">Servicio de asistencia en temas de investigación — SENAMHI<br>'
             'Ing. Jonathan Aaron Paredes Quispe</p>' if d.get("portada") else "")
    return f"""<section class="{' '.join(clases)}" id="s{n}">
<p class="kicker">{d['kicker']}</p><h1>{d['titulo']}</h1>{autor}
<div class="cuerpo">{fig}<div class="texto">{texto}</div></div>
</section>"""


def presentacion():
    cuerpo = "\n".join(diapositiva(n + 1, d, t) for n, (d, t) in enumerate(zip(DIAPOS, CONTENIDO)))
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<title>Entregable 4 — Incertidumbre, señal y tiempo de emergencia</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>{CSS_DECK}</style></head>
<body><div class="progress"></div>
<button id="tema" title="Cambiar entre fondo claro y oscuro (t)"></button>
{cuerpo}
<button class="nav" id="prev" title="Anterior (←)">‹</button><button class="nav" id="next" title="Siguiente (→)">›</button>
<div class="footer"><span>Entregable 4 — El Niño y cambio climático · SENAMHI</span>
<span>← → avanzar · f pantalla completa · t tema · clic en la figura para ampliar · Cartillas: cartillas_e4.html</span><span id="num"></span></div>
<div id="zoom"><img alt=""></div>
<script>{JS_DECK}</script></body></html>"""


CSS_CART = CSS_COMUN + """
body{max-width:920px;margin:0 auto;padding:1.5em;}
.portada-c{text-align:center;padding:2em 0 1em;border-bottom:2px solid var(--accent);margin-bottom:1.5em;}
.portada-c h1{color:var(--accent);margin:.2em 0;}
.indice{columns:2;font-size:.95em;}
.cartilla{background:var(--panel);border:1px solid var(--border);border-left:6px solid var(--accent2);border-radius:10px;
padding:1em 1.4em;margin:1.4em 0;page-break-inside:avoid;}
.cartilla h2{margin:.1em 0 .4em;color:var(--accent);font-size:1.3em;}
.num{display:inline-block;background:var(--accent2);color:#fff;border-radius:999px;padding:.05em .65em;font-size:.8em;margin-right:.4em;}
.cartilla img{width:100%;border:1px solid var(--border);border-radius:6px;background:#fff;margin:.4em 0;}
.cartilla h3{font-size:1em;color:var(--accent2);margin:.8em 0 .2em;text-transform:uppercase;letter-spacing:.05em;}
.cartilla ul{margin:.2em 0;padding-left:1.2em;} .cartilla li{margin-bottom:.25em;}
.explica{display:grid;grid-template-columns:1fr 1fr;gap:1em;margin-top:.6em;}
.explica>div{background:var(--panel2);border-radius:8px;padding:.5em .9em;border-top:4px solid var(--formal);font-size:.95em;}
.explica>div.basico{border-top-color:var(--basico);}
.explica h3{margin-top:.2em;} .explica .formal h3{color:var(--formal);} .explica .basico h3{color:var(--basico);}
.explica ul,.explica ol{padding-left:1.15em;}
@media (max-width:700px){.explica{grid-template-columns:1fr;}}
.aprende{background:var(--panel2);border-radius:8px;padding:.5em .8em;font-weight:500;}
dl{display:grid;grid-template-columns:auto 1fr;gap:.2em .8em;margin:.2em 0;} dt{font-weight:700;color:var(--accent);} dd{margin:0;}
@media print{body{max-width:none;padding:0;} .cartilla{page-break-after:always;border:none;margin:0;} .portada-c{page-break-after:always;}}
"""


def cartillas():
    items = []
    for n, d in enumerate(DIAPOS, 1):
        c = d["cart"]
        fig = f'<img src="{img64(d["fig"])}" alt="">' if d["fig"] else ""
        leer = "".join(f"<li>{x}</li>" for x in c["leer"])
        pal = "".join(f"<dt>{html.escape(a)}</dt><dd>{html.escape(b)}</dd>" for a, b in c["palabras"])
        items.append(f"""<article class="cartilla" id="c{n}"><h2><span class="num">{n}</span>{d['titulo']}</h2>{fig}
<h3>¿Qué muestra?</h3><p>{c['muestra']}</p>
<div class="explica"><div class="formal"><h3>Explicación formal</h3>{d['formal']}</div>
<div class="basico"><h3>Explicación básica</h3>{d['basico']}</div></div>
<h3>¿Cómo se lee?</h3><ul>{leer}</ul>
<h3>¿Qué aprendemos?</h3><p class="aprende">{c['aprendemos']}</p>
<h3>Palabras clave</h3><dl>{pal}</dl></article>""")
    indice = "".join(f'<li><a href="#c{n}">{d["titulo"]}</a></li>' for n, d in enumerate(DIAPOS, 1))
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<title>Cartillas — Entregable 4</title><meta name="viewport" content="width=device-width, initial-scale=1">
<style>{CSS_CART}</style></head><body>
<div class="portada-c"><p class="nota">Entregable 4 · SENAMHI</p>
<h1>Cartillas de la presentación</h1>
<p>Apoyo para el expositor, una cartilla por diapositiva: qué muestra, explicación formal y explicación básica, cómo leer la figura, qué aprendemos y palabras clave.</p>
<ol class="indice">{indice}</ol></div>
{''.join(items)}
</body></html>"""


def main():
    (AQUI / "presentacion_e4.html").write_text(presentacion(), encoding="utf-8")
    (AQUI / "cartillas_e4.html").write_text(cartillas(), encoding="utf-8")
    for f in ("presentacion_e4.html", "cartillas_e4.html"):
        print(f"{f}: {(AQUI / f).stat().st_size / 1e6:.1f} MB, {len(DIAPOS)} diapositivas/cartillas")


if __name__ == "__main__":
    main()
