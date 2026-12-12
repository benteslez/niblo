# Niblo — instrucciones para Claude

## Subir los cambios

- **Versión**: al subir, cambiar `CACHE_NAME` en `sw.js`, `BUILD_ID` en `oposicion.html` **y** `NIBLO_BUILD` en `index.html` (mismo número; el de la oposición se ve al pie de su inicio y el de Niblo en Ajustes → «¿La app no se actualiza?»). El documento de Niblo se sirve **red primero** (`no-cache`, 4 s de espera y luego la copia guardada) y la app busca versión nueva al volver a primer plano: no volver a stale-while-revalidate, que dejaba la versión vieja varias aperturas. GitHub Pages tarda 1-3 minutos en publicar; si el usuario «no ve los cambios», comprobar primero que el despliegue («pages build and deployment») terminó y que el número de versión coincide.

- Al terminar un cambio, sin preguntar: commit, push a la rama de trabajo,
  abrir una pull request contra `main` y fusionarla.
- Parar y avisar solo si la pull request tiene conflictos o algún check falla.
- Si el cambio necesita SQL nuevo, va en `supabase/migrations/NNN_nombre.sql`
  (idempotente) y hay que decir claramente que se ejecuta en el SQL Editor de
  Supabase: eso lo hace el usuario.

## Niblo: Recetas y Gestiones (`index.html`; petición del usuario, 14-10-2026)

- **Recetas** abre una pantalla intermedia (`recetas_menu`, `renderRecetasMenu`) con dos tarjetas: **Biblioteca** y **Plan Semanal**. El área `plan` sigue existiendo (chips, permisos) pero con `oculta: true`: no sale en el inicio. La marca de la cabecera vuelve del plan/biblioteca a esa pantalla, y desde ella al inicio. `AREAS[].alias` hace que un hogar con `plan` vea Recetas y uno con `documentos` vea Gestiones (sin SQL).
- **Gestiones** (área `gestiones`, sustituye a la tarjeta Documentos; Documentos es su pestaña): pestañas **Todo** (vencido y próximo de todos los ámbitos: gestiones pendientes, caducidades de documentos y fin de contrato de inquilinos, con filtro por ámbito), **Pisos**, **Lima**, **Familia** y **Documentos**. Código: módulo `GS` / `GSUI` junto a `DOCS` (prefijo `gs`, CSS `gs-`).
- **Pisos**: los alquilados (rol `propietario`: inquilinos, ingresos, balance y préstamo) y aquel donde somos inquilinos (rol `inquilino`: solo gastos y gestiones). Ficha con Resumen (año, balance, gastos por categoría, mes a mes), Movimientos (gasto/ingreso/gestión, pagado/cobrado, repetición, CSV), Inquilinos (contrato, renta, fianza, «Registrar cobro») y Préstamo.
- **Amortización** (motor `gsSimular`, entre `/*@motor-inicio*/` y `/*@motor-fin*/` de `index.html`): sistema francés mensual **calculado como el Excel del plan de amortización** del usuario (interés sobre el saldo a principio de mes, cuota ordinaria y la amortización extra del mismo mes después; comprobado fila a fila contra los 36 meses del Excel, diferencia máxima 0,005 €). Revisiones de interés (recalculan la cuota sobre las que quedan) y amortizaciones anticipadas (`plazo` mantiene la cuota, `cuota` mantiene el plazo; las registradas se aplican en el mes de su fecha). **Objetivo por préstamo** (`obj_fecha`, y `obj_importe` si es «amortizar un total hasta esa fecha»): la amortización **recomendada** de cada mes se recalcula con lo registrado, igual que el Excel (liquidar en fecha: `PMT(saldo, tasa, meses que quedan) − cuota`; total: `(total − amortizado) / meses que quedan`). El panel del préstamo (`gsPrestDetalle`) es deliberadamente **visual y no una tabla**: anillo de progreso, «Este mes» con botón de registrar, simulador «¿Y si amortizo…?» (extra mensual, pago único, plazo vs cuota, «¿cuánto necesito para acabar en N meses?»), gráfico de la deuda (SVG propio, con ficha al pasar el cursor), año a año, y la tabla mes a mes plegada. Condiciones del banco: `min_amort` (aviso si la amortización queda por debajo) y `max_anual_pct` (medidor sobre el **capital inicial**: es una interpretación, avisada en la pantalla). El **ahorro de intereses** se calcula contra «solo la cuota» con los mismos parámetros; el Excel del usuario usa para uno de los préstamos una referencia de la tabla del banco que parece incluir intereses ya pagados antes del plan, así que su ahorro sale mayor que el de la app. El capital de un préstamo es el **saldo pendiente en la fecha de la primera cuota**, no el original. **Privacidad: el repositorio es público; no se guardan en él cifras de préstamos, nombres de pisos ni direcciones** (los datos viven solo en Supabase; un SQL con datos personales se da por el chat y no se versiona).
- **Pagos de la hipoteca = gastos del piso** (sin SQL): un gasto de categoría **«Hipoteca»** en un piso con **un único préstamo** cuenta como cuota pagada de ese préstamo (`gsPagosHipoteca`); si el piso tiene varios, no se enlaza solo. En el mes del pago, el motor usa **lo pagado** en vez de la cuota teórica (capital = pagado − intereses, mínimo 0); un pago fuera del calendario del préstamo no cambia el saldo. **«Hipoteca (otros)»** es para pagos de la hipoteca que no son una cuota del calendario (intereses del primer periodo, comisiones…): se enlaza y se lista, pero no cambia el saldo. La pestaña Préstamo lista los pagos con su explicación y un botón «No es una cuota» / «Es una cuota» (cambia la categoría), y «Este mes» ofrece «Registrar la cuota pagada» (abre el gasto rellenado). «Sin amortizar» ignora los pagos reales: es la referencia teórica.
- **Datos**: `supabase/migrations/011_gestiones.sql` (tablas `gs_*` con RLS por hogar, Realtime y área `gestiones`), `012_gestiones_origen.sql` (`origen_id`: cada pago recurrente enlaza con su siguiente; sin ella se usa el criterio antiguo con importe) y `013_gestiones_plan.sql` (objetivo y condiciones del préstamo); los ejecuta el usuario. Tiempo real en un segundo canal (`realtime:niblo-gs`, `rtUnirGestiones`) para que, si faltan las tablas, no afecte al canal de siempre. Sergio comparte todo por hogar.
- **Pagos en COP** (petición del usuario, 15-10-2026; `supabase/migrations/015_gestiones_moneda.sql`): un gasto o ingreso puede ser en pesos colombianos. `importe` es **siempre euros** (totales, balance y préstamos no cambian); además `moneda`, `importe_cop`, `tasa_cop` (COP por 1 €), `tasa_prov` y `tasa_manual`. El cambio es el **del día del pago** (`fecha`), de mercado (currency-api por fecha, jsDelivr y currency-api.pages.dev; no es el del banco, de ahí el campo «Cambio» manual, que manda). Si el movimiento no está hecho o su fecha es futura, el cambio es **provisional** (el último disponible, se muestra «≈» y «(provisional)»); `gsActualizarCambios` lo pasa al de su día cuando está hecho y la fecha ya llegó. Los cambios de días pasados se guardan en `localStorage` (`niblo.gs.cop.<fecha>`). La siguiente de un pago recurrente en COP hereda los pesos y sale provisional. Desde el sandbox no hay red hacia esas APIs: se probó con mocks (`t_cop.js`), no contra la fuente real. Sin la 015 solo falla guardar en COP (aviso claro).
- **Suministros del piso** (petición del usuario, 15-10-2026; `supabase/migrations/016_gestiones_suministros.sql`): el check «Activar suministros (vivimos aquí)» de Editar piso (`gs_propiedades.suministros_activos`) saca círculos de acceso directo bajo el título del piso (`gsCirculos`; tabla `gs_suministros`: nombre, empresa, web, nº de contrato, `aviso_dias`, icono opcional —automático por el nombre—). Se añaden y editan desde Editar piso (o con el círculo «+»). Pulsar un círculo abre una hoja con los datos, el próximo pago y los últimos; «Registrar pago» crea un **gasto del piso** (categoría «Suministros», `gs_gestiones.suministro_id`), así que sale en el historial y el balance; «Programar pago» lo crea pendiente y mensual por defecto, y al pagarlo se crea el siguiente heredando el suministro. **Aviso**: el círculo se marca en ámbar (dentro de `aviso_dias`) o rojo (vencido) con «!», y el Resumen del piso lista «Suministros por pagar»; no hay notificaciones push (web estática). Sin la 016 la app sigue igual, sin el check ni los círculos.
- **Inquilinos: varios a la vez y NIF** (petición del usuario, 15-10-2026; `supabase/migrations/017_gestiones_nif.sql`, columna `gs_inquilinos.nif`): «Nuevo inquilino» tiene «+ Añadir otro inquilino» (nombre, NIF, teléfono, correo; se guardan como filas aparte con la nota «Inquilino del contrato de …»; la renta, la fianza y las fechas solo van en el primero para no contar dos veces ingresos ni avisos de fin de contrato). El NIF sale en la tarjeta. Los campos NIF y «Activar suministros» se muestran siempre; sin la 017/016 se avisa al guardar en vez de ocultarlos.
- **Aspecto de Gestiones** (petición del usuario, 15-10-2026): al abrir Gestiones sale arriba un **atajo al piso donde vivimos** (`gsPisoActual`: el que tiene activados los suministros; si no, aquel donde somos inquilinos) con sus círculos. Las tarjetas de los pisos llevan **un color propio** (`gsColorPiso`, por posición) con la franja y el degradado de ese color y la etiqueta «Vivimos aquí» en el actual. Los círculos de suministros llevan el color de su icono (`GS_ICONO_COLOR`) y el icono sale automático por el nombre (agua, luz, gas, internet, móvil, teléfono fijo/Claro ☎️, salud/Colsanitas 🌿, aportes/seguridad social 💊, basuras, calefacción) o se elige en el formulario. Los formularios de Gestiones alinean los campos de media anchura **solo en escritorio** con una altura mínima de la etiqueta (`@media (min-width: 601px)`); **no usar `subgrid` ahí**: en Safari (iPhone) descolocaba y desbordaba todo el formulario (16-10-2026), y en Chromium no se veía. Guardar un suministro cierra el formulario y **no** vuelve a abrir Editar piso.
- **Lima: veterinario y síntomas** (petición del usuario, 15-10-2026; `supabase/migrations/018_lima_veterinario.sql`, tablas `gs_lima_visitas` y `gs_lima_sintomas`; es el equivalente de «Pediatra» de Pablo): la pestaña Lima (`gsVistaLima`) tiene «Registrar visita» (veterinario con lista de los ya usados que rellena clínica, dirección y teléfono; fecha y hora, **con fecha futura es una cita programada** y sale en Todo; motivo, detalle, cómo quedó, peso, enlace a resultados y notas), «Registrar síntomas» (fecha y hora, temperatura y lista de síntomas de perro **más un campo «¿Otro síntoma? Escríbelo»**: lo escrito se guarda tal cual en `lista` junto a las claves de la lista —sin tabla ni SQL nuevo—, sale así en el registro y en el informe y queda como opción marcable la vez siguiente; rango habitual 38–39,2 °C, **orientativo**, la app apunta y no decide), «Informe» (peso, síntomas, visitas y vacunas de un periodo, se abre para imprimir o guardar como PDF) y «Veterinarios guardados» (salen de las propias visitas, sin tabla). KPIs: próxima cita, peso, últimos síntomas y gasto. Las vacunas y gastos siguen siendo gestiones normales (`gs_gestiones`, ámbito `lima`). Sin la 018 sale un aviso y los botones explican la migración. Prueba: `t_vet.js`.
- **Categorías de Documentos «Identificación» y «Vacunas»** (petición del usuario, 15-10-2026; `019_documentos_categorias.sql`, que las añade a los hogares existentes sin duplicar): también están en `DOCS_TIPOS_INICIALES` (hogares nuevos) y con color propio en `DOCS_COLORES`. Los tipos de cada hogar son filas de `document_types`, editables desde el botón de tipos.
- **Diseño de Documentos** (petición del usuario, 15-10-2026: que ocupe menos, sea más rápida y más visual): cada documento es una **ficha compacta de una fila** (emoji, título, fecha y estado; degradado simple del color del tipo, sin desenfoques ni animaciones) y la página lleva buscador, filtros por estado (Todos / Por renovar / Vigentes / Sin caducidad), agrupar y ordenar en desplegables, «plegar todo», **grupos plegables que se recuerdan** (`niblo.docs.plegados`) y el aviso de caducidades en una línea que se despliega. Buscar y filtrar solo repinta el listado (`#doc-listado`, `docsPintarListado`). El título del grupo es el `<summary>` de un `<details>`.
- **Familia en tres columnas** (petición del usuario, 16-10-2026; `gsVistaFamilia`): **Rubén** (`asignado = ruben`, texto azul), **Común** (sin asignar y también Pablo, ámbar oscuro) y **Sergio** (verde), cada una con su recuento y un «+» que abre el alta con esa persona. En el móvil las columnas van **una debajo de otra** (petición del usuario). El selector «Para» del formulario dice «Común» en vez de «Toda la familia». Prueba: `t_fam.js`.
- **Arrastrar entre columnas en Familia** (petición del usuario, 16-10-2026; `gsArrastreFamilia`): arrastrar una fila a otra columna cambia `asignado` (Rubén → `ruben`, Común → `null`, Sergio → `sergio`; guardado optimista, se revierte si falla). Con ratón se arrastra tras mover 6 px; en táctil hay que **mantener pulsado ~320 ms** y arrastrar (el desplazamiento normal no se rompe; `touchmove` solo se cancela con el arrastre activo). Un clic suelto sigue abriendo la edición; soltar fuera de las columnas no hace nada. Las filas llevan `data-gid`. Prueba: `t_fam.js`.
- **Síntomas de Pablo escritos a mano** (petición del usuario, 22-10-2026; `htmlSintomaOpciones`, `leerSintomas`, `sintOtro`): en «Registrar síntomas» de **Pediatra**, en el modal «Síntomas» del **registro diario** (alimentación, tomas, sueño…) y en **Editar registro** hay un campo «¿Otro síntoma? Escríbelo». Lo escrito se guarda **tal cual** en `STATE.sintomas[].lista` junto a las claves de `SINTOMAS` (sin cambios de datos ni SQL; se sincroniza con el documento de Pablo). El diario y Pediatra leen y escriben la **misma lista**, así que un síntoma sale en los dos sitios, en la línea del día y en el informe para el pediatra (`sintEt`; el texto libre se escapa con `esc`); los escritos antes quedan como opción marcable. Prueba: `t_pb.js`.
- **Menú desde los 8 meses** (petición del usuario, 10-11-2026; PDF «Menú semanal de Pablo (8 meses)»): del 10-11-2026 al 10-03-2027 el plan de comidas es **el calendario del PDF tal cual** (desayuno, comida, cena y días de cocinar con sus bases A-D). `tools/menu8/leer_pdf.py` lo extrajo a `tools/menu8/calendario.json` (por coordenadas: `pdftotext -bbox`); `tools/menu8/generar.py` escribe `<script id="pb-menu8-data">` (días con componentes, «esta noche» —descongelar, remojar—, sesiones con raciones, ingredientes y pasos, y la **lista de la compra por sesión** con el tipo exacto de cada producto: corte de res, molida magra, contramuslo sin piel…). En la app (`M8`, `htmlMenu8`, `m8Fila`): la tarjeta de **Hoy** y la del día del calendario son filas por comida con su título y emoji (estilo del plan de dieta de Niblo) que se despliegan; tira de la semana en Hoy; **Cocina** tiene las pestañas **Menú** (semana), **🛒 Compra** (casillas **sincronizadas** entre los móviles en `STATE.compraMenu`, colección `{ id: m8c_<sesión>_<producto>, ses, k, hecho }`; desmarcar cambia `hecho`, no borra; lo marcado antes en `localStorage` se migra solo; «Copiar») y **🍳 Cocinar**; el calendario marca 🍳 y el alérgeno nuevo. «¿Cómo le fue?» solo en alimentos nuevos (alérgenos con los ids del seguimiento de alérgenos). Las **cantidades son orientativas** (el calendario no las da: escaladas de las 4 recetas del PDF y sus desayunos rápidos; dicho en la app); las 4 bases de la primera semana llevan la receta del PDF y las demás su mismo método. El plan antiguo (`tools/plan_ac`) sigue en los datos pero no se muestra en esas fechas. **Sustituciones** (`SUSTITUCIONES` en `generar.py`; `calendario.json` queda como el PDF): **arracacha → papa** (petición del usuario, 10-11-2026: no es fácil de encontrar; mismo papel de «harina»); la comida y la base lo dicen («🔁 Cambiado respecto al PDF»). **Tiempos y temperaturas** (petición del usuario, 10-11-2026; el PDF no los da): `pasos_base` arma cada base como una agenda («a los N min, añade…») con la tabla `T` (minutos **orientativos para Bogotá**, ~2.600 m, desde que hierve) y `PRESION` (olla a presión para res, ternera, garbanzo y fríjol); los desayunos (`PLATOS`) llevan fuego y minutos; las temperaturas del centro son las del USDA (ave 74 °C, carne picada 71 °C, cerdo y pescado 63 °C). La app lo dice (`M8_NOTA_T`). **Ordenadas por minutos** (petición del usuario, 11-11-2026): cada paso es «Antes de empezar · …», «Min N · …» (Min 0 = cuando el agua rompe a hervir; lo que más tarda marca el final y lo demás entra a tiempo de acabar a la vez), «Al terminar · …», «Mientras se cuece · …» y «Con olla a presión · …»; `m8Paso` pinta la etiqueta. Para cambiar el menú: editar `calendario.json` (o volver a leer un PDF nuevo) y `python3 tools/menu8/generar.py`.
- **Calendario de visitas de Pediatra** (petición del usuario, 10-11-2026; `htmlCalVisitas`, `pvVer`/`pvMes`/`pvIrMes`/`pvDia`): el «Historial de visitas» tiene «☰ Lista / 📅 Calendario» (se recuerda en `niblo.pv.vista`). Cada día con visita sale con el **color de su especialidad** (`tonoEspecialidad`, el mismo de la etiqueta de la lista); si hay varias especialidades el mismo día, la casilla se parte en sus colores y lleva un punto por visita; las programadas, con borde discontinuo. Leyenda de especialidades, enlaces a los meses con visitas y, debajo, las visitas del mes o del día pulsado (las mismas tarjetas de la lista). Sin SQL.
- **Pausar el registro diario de Pablo** (petición del usuario, 29-10-2026; `STATE.pausasRegistro`, colección sincronizada `{ id, ini, fin }`, `fin` null mientras dura; `diaPausado`, `pausaActual`): la opción está al final del «+» de «Registrado hoy» (`modalAnadir` → `modalPausarRegistro` / `reanudarRegistro`; se puede empezar en un día anterior y quitar pausas pasadas). Los días en pausa **no cuentan**: semáforo de sueño, leche y pañales (`semDiasPrevios(n, true)`, `semEnPausa`), medias y gráficas del Resumen (`mlPorDia`, `minutosPorDia`, pañales en null), informe (tomas, pañales, sueño), comparaciones con ayer, aviso de «fórmula baja» del plan, puntuación del esquema del día y previsiones (`wnDiasRaros().has` devuelve 2 → peso 0; sin barra ni «lo que suele venir» mientras dura). La tarjeta y los accesos rápidos salen en gris; al reanudar, `fin` = ese día (a medias tampoco cuenta) y la tarjeta de hoy vuelve a estar activa. Lo que se apunte en pausa se guarda igual. Sin SQL.
- **Plan de déficit de Rubén, ciclo de 3 meses** (petición del usuario, 10-11-2026; `pc-plan-data`, `tools/plan_deficit/generar.py`): del **10-11-2026 al 9-2-2027** (92 días, 1.850 kcal; domingo con comida y cena libres, 2.200). El generador **no calcula días nuevos**: cada día es la copia exacta (gramos y macros) de un día ya publicado de septiembre de 2026, en cuatro semanas plantilla (D, A, B, C) sin repetir plato dos días seguidos; es idempotente y conserva lo anterior al 10-11. Campos nuevos del día: `ciclo_dia`/`ciclo_total` («Día N de 92» en la cabecera), `semana`, `descarga` (semanas del 21-12 y del 1-2: aviso en la pestaña Entreno) y `nota`. **Navidad** (supuesto, avisado al usuario): las dos comidas libres del domingo pasan a la cena del 24 y la comida del 25 (y 31 / 1 de enero); los domingos 27-12 y 3-1 son días normales. **Rutinas** (`PC_ENTRENOS`, claves `fz_*`; las antiguas se conservan para los días de septiembre y la vista Entrenos solo enseña las vigentes, `PC_ENTRENOS_ORDEN`): mismos días y mismo material (barra, discos, mancuernas, banco; sin polea ni barra de dominadas), énfasis en pecho, hombro, brazos, abdomen y espalda; series directas por semana en `PC_ENTRENO_SEMANA` (pecho 28 sin cambios, bíceps 19, espalda 13, hombro 13, tríceps 11, abdomen 20, pierna 10 de mantenimiento). Los pesos de los ejercicios que ya existían son los de septiembre (no se inventan pesos: los nuevos dicen «calibra»). Las 1.850 kcal vienen del plan anterior, no de un cálculo con peso y altura.
- **Diario de sueño de Restaura** (petición del usuario, 11-12-2026; PDF «Diario de Sueño de mi Bebé» + instructivo que mandó la consultora de sueño; módulo `DS` antes de `htmlSuenoEnCurso`): tarjeta **lo primero de Hoy** (`DS.htmlTarjetaHoy`) con la semana, los días (Lun-Dom), los 4 símbolos de la hoja como pinceles (durmiendo = cuadro oscuro, despierto = «/», comiendo = F, llorando = X, y borrar) y la fila del día en dos franjas (Día 06-18 / Noche 18-06); se toca o se arrastra (`pointer*`, `touch-action:none` en `[data-ds-rejilla]`); tocar un cuadro que ya tiene ese símbolo lo quita. «Medias horas» parte cada hora (la hoja lo permite: «puedes dividir el cuadro»). **Hoja semanal** (`#ds-hoja`, a pantalla completa): la tabla 7 × 24 como la hoja, notas de la semana (aviso si no caben en los 12 renglones), «Rellenar la semana con lo apuntado», «Ver e imprimir PDF», «Enviar PDF» (`navigator.share` con el archivo) y «Descargar». **Cada fila va de las 6:00 a las 6:00 del día siguiente** (`diaHoja`: antes de las 6 sigue siendo la fila de ayer). Datos: colección sincronizada `STATE.diarioSueno` (`{ id: "ds_<fecha>", fecha, s }`, `s` = 48 hex, uno por media hora desde las 6:00: 1 durmiendo, 2 despierto, +4 F, +8 X; y `{ id: "dsn_<lunes>", semana, notas }`); sin SQL. **Rellenar con lo apuntado** (`rellenarDia`): solo cuadros vacíos; durmiendo = sueños registrados (por la mitad de cada media hora), F = tomas de leche, despierto = entre el primer y el último dato de la fila (y hasta ahora si es hoy y hay algo apuntado); llorando y las comidas sólidas no salen de ningún registro, van a mano. **PDF idéntico**: la hoja original (A4, ReportLab) va incrustada en base64 en `#pb-ds-pdf` y `DS._pdf` le añade una **actualización incremental** (objetos 10 = capa, 11 = «q», y una versión nueva de la página 5 con `Contents [11 9 10]`): el contenido original no se toca. Coordenadas sacadas del PDF (rejilla x = 62.3622 + 21.25984·col, y = 613.7008 − 24.09449·fila; huecos de semana y nombre desde x = 494.5; renglones de notas en x 34 / 209.8 / 385.5, y 429.4 / 415.3 / 401.1 / 386.9); texto en Helvetica (F1/F2 del propio PDF, WinAnsi, anchos AFM en `ANCHO`). Si la consultora manda otra versión de la hoja, hay que volver a sacar esas coordenadas. El repositorio es público: la hoja en blanco queda accesible en él.
- **Google Sheets**: no hay sincronización automática (una web estática no puede escribir en Drive sin autorización). Hoy: botones **CSV** (se abre en Excel/Sheets). Opción pendiente: Apps Script como webhook de la hoja, cuando el usuario aporte el Excel.
- `isoLocal` NO existe en el script principal de `index.html` (vive en el de Pablo): usar `hoyISO()` o `gsIso`.

## Supabase: tráfico de salida (egress) — plan gratuito (aviso de Supabase, 15-10-2026)

- El plan gratuito incluye 5 GB/mes de salida; Supabase avisó de que se superaban (política de uso justo desde el 14-11-2026). **Regla: nada de descargar documentos o tablas enteras en cada sincronización.** Una consulta que se repite (cada guardado, cada 2 min, cada vez que se vuelve a la app, cada aviso en vivo) debe pedir primero una marca barata (`modificado`/`actualizado`) o usar un cursor, y bajar el contenido solo si cambió.
- **Oposición** (`bajar()`): los temas se piden primero solo con metadatos (sin `datos`, que lleva el tema entero) y el contenido se baja únicamente de las filas que el dispositivo no ha procesado (`SYNC.vT[tema] = actualizado`, se guarda en `gestion_hub_sync_v1`). El cursor incluye siempre la última fila (−2 min), así que sin esto cada sincronización bajaba el último tema entero.
- **Niblo** (`sincronizarPablo`, `sincronizarInterno`): el documento de Pablo se baja entero solo si lo avisa el tiempo real (`_forzarBajada`), si el canal no está conectado, si no hay marca vista (`niblo.pablo.visto`) o si pasaron 3 min; si no, se pregunta solo `modificado`. Las listas de ids para detectar borrados remotos (`recetas?select=id`, `ingredientes?select=clave`) van como mucho cada 5 min o tras un aviso en vivo. Un fallo de la parte de Pablo ya no deja `ultimoSync` atrás (antes cada intento siguiente bajaba todas las recetas).
- `014_pablo_realtime_ligero.sql` (opcional): `pablo_estado` con identidad de réplica por defecto, para que el tiempo real mande solo el documento nuevo y no también el anterior.
- Si se vuelve a avisar: Usage Dashboard de Supabase → Egress; medir con un banco de pruebas que cuente los bytes de cada respuesta antes de optimizar a ciegas.

## Hub de la oposición (`oposicion.html`): contenido de los temas

Regla del usuario para **todos los temas, siempre**: prima la **literalidad**.

- El texto de la norma se copia **literal** del texto consolidado del BOE
  (PDF o web), como bloques `>` en los apuntes, y se comprueba palabra por
  palabra contra la fuente. Nada de paráfrasis donde el examen pregunta letra.
- Lo que no sea texto legal (doctrina del TC, datos de la institución,
  esquemas) se marca como tal y lleva su fuente. No inventar: si falta la
  fuente, se deja «pendiente» y se pide al usuario.
- **Etiqueta de fuente** en todo lo que salga de una fuente oficial (pedido por
  el usuario): `[[COD]]` o `[[COD|https://…]]` en línea, y `> [[COD]]` como
  primera línea de un bloque literal que no sea del BOE (por defecto, BOE). Los
  códigos están en `FUENTES` (`oposicion.html`): BOE, DOUE, PE, CONSEJO_UE,
  COMISION, TJUE, TC, CONGRESO, SENADO, CGPJ, SEGSOCIAL, SEPE, MUFACE, HACIENDA,
  IGAE, TCU, AIREF, DEFENSOR, TRANSPARENCIA, CTBG, GOBES. Fuente nueva → código nuevo.
- **Dónde viven los temas:** cada tema desarrollado es `temas/<id>.json`
  (formato `gestion_hub_config`, un tema, con `_exportedAt`) y se apunta en
  `temas/indice.json` con ese mismo sello. Cambiar un tema = nuevo sello. No se
  incrustan en `oposicion.html`. Herramientas y estado del trabajo:
  `herramientas/oposicion/` y `PROGRESO_TEMAS.md`.
- Cada pregunta de test cita su artículo (`cat`) y se apoya en un fragmento
  literal; los distractores cambian un plazo, una mayoría, un órgano o una
  palabra, como en el examen real (GACE-L).
- Las preguntas de exámenes oficiales se copian literales, con `real`
  (convocatoria, ejercicio y número) y la respuesta de la plantilla oficial.
- Ajustarse al epígrafe literal del programa de la convocatoria.

### Guía de la academia (PDF) = índice del tema (regla del usuario, 6-10-2026)

- Cuando el usuario aporta un **PDF de la academia** para un tema, **su orden y sus puntos son el índice del tema**: los epígrafes en grande (bloques) y los
  puntos en negrita de la guía son los bloques y apartados de los apuntes, **en ese orden y con esos nombres**; no se reordena ni se inventa otra estructura.
  Cada punto lleva el contenido que le corresponde (texto literal de la norma, fichas, cuadros y esquemas de la guía en su sitio).
- Se puede **ampliar** un punto con la **legislación vigente** (texto literal consolidado, fuentes oficiales) cuando sea oportuno y necesario para estudiarlo
  mejor; lo añadido no está en la guía y se dice (p. ej. «ampliación de la guía» en el título o un aviso). Si la guía discrepa de la norma, prevalece la norma.
- Si un punto de la guía solo se desarrolla en otro tema (p. ej. instituciones), se remite allí en lugar de duplicarlo.

### Estructura fija de los apuntes (plantilla de todos los temas)

Modelo: tema I.2. Se aplica igual en todos los temas para que se estudien del mismo modo.

- **Mapa del tema** al principio: el epígrafe literal convertido en preguntas
  (una por bloque: I, II, III…), con los artículos y las leyes de cada una.
- **Bloques**: cada uno es un apartado de nivel 1 que se abre con un recuadro
  de guía `@> **▸ Dónde estamos.**` / `@> **▸ Qué vas a ver.**` y se cierra
  (al final de su último subapartado) con `@> **▸ En resumen.**` y el enlace
  `**→ Siguiente: …**`.
- **Numeración estricta**: bloque (I) → apartado (`I.4`, nivel 2) → artículo
  (`### 4.3 …`). Remisiones con el formato `→ II.4` o `→ II.4.2`.
- **Orden**: el de los artículos. Las leyes de desarrollo van dentro de su
  bloque, también en el orden de sus artículos.
- **Cada artículo, siempre igual**: primero el texto literal (`lit`), después
  la ficha (`=> Casilla: texto`, y `=> - punto` para los puntos). La ficha no
  repite la ley: la desmonta.
  - Ficha de **derecho**: Titulares · Contenido · Límites · Protección ·
    ⚠ Ojo en el examen.
  - Ficha de **institución o procedimiento**: Qué · Quién · Cómo ·
    Plazos y mayorías · ⚠ Ojo en el examen.
  - Casilla sin contenido: «—». Nunca se cambia el orden de las casillas.
- Al final: el **Cierre** (repaso por bloques, con «Cómo se pregunta»). Las **preguntas de exámenes oficiales NO van en los apuntes**
  (petición del usuario, 5-10-2026): viven en el **test** del tema («Práctica activa»). Los generadores pueden seguir escribiendo un
  apartado «Cierre 1» con recuadros `%>`: `Tema._cierre1_al_test` (en `plantilla.py`, al publicar) lo quita, pasa al test las preguntas
  que falten (con su `real` y el porqué de cada opción) y reescribe las remisiones «→ Cierre 1» («está en el test»).
- **Preguntas de exámenes oficiales, siempre con el mismo formato** (en el
  apartado del artículo; en «Cierre 1» solo en el generador, no se publica): recuadro **interactivo** (`%>`) con
  el enunciado y las cuatro opciones **literales** del cuestionario. La
  correcta **no se ve** hasta pulsar una opción: entonces la elegida sale en
  verde o rojo, la correcta en verde, y aparece el porqué de **cada** opción
  (qué dato cambia cada distractor), con citas literales. La corrección del
  test de esas preguntas lleva la misma explicación.
- **Coherencia plantilla ↔ ley, siempre:** la respuesta de la plantilla se
  comprueba contra el texto legal (`examen(..., apoyo=[...])`): los datos que
  la hacen correcta tienen que estar literales en la norma y en esa opción, y
  ningún distractor puede tenerlos todos. Si no casa, el generador se detiene
  y se avisa al usuario (posible error de la plantilla o impugnación); nunca
  se publica una respuesta que contradiga la ley.

### Test real global (`#/real`)

- Solo preguntas **literales** de exámenes oficiales que aporte el usuario
  (cuestionario + plantilla). **Nunca** se añade ninguna inventada ni se
  rellena «de ejemplo»; hasta que las aporte, el test real está vacío.
- Datos en `oposicion.html`, `<script type="application/json" id="tests-reales">`:
  `{"_formato":"tests_reales_v1","examenes":[{ id, titulo, anio,
  acceso:"libre"|"promocion"|"extraordinaria"|"estabilizacion", convocatoria, ejercicio, fecha,
  plantilla:"provisional"|"definitiva", fuente, corte?, minutos?, penalizacion?,
  preguntas:[{ n, q, o:[…], c, tema?, reserva?, anulada?, e? }] }]}`.
  `c` es el índice (0 = a) de la respuesta de la plantilla; `tema` es el
  código del programa (`"I.2"`) si se puede asignar con seguridad; `corte`,
  la puntuación directa mínima publicada para ese examen (solo si hay fuente);
  `minutos` y `penalizacion`, solo para accesos sin condiciones vigentes
  (extraordinaria), copiados de su convocatoria.
- Antes de publicar: enunciado y opciones copiados literales del cuestionario,
  respuesta de la plantilla comprobada contra la ley (como en los apuntes) y
  avisar al usuario de cualquier respuesta que no case. Mientras el usuario no
  decide, la pregunta se publica **retenida** (`retenida: "motivo"`, `RETENIDA` en
  `boe/leyes25X.py`): se ve con su texto legal, pero queda fuera del repaso y del
  examen (como una anulada).
- **Discrepancias** (decisión del usuario, 4-10-2026): cuando la plantilla no casa
  del todo con la norma o la fuente oficial, se **mantiene la respuesta de la
  plantilla** y la pregunta lleva la etiqueta **«⚠ Discrepancia»** y, debajo, la
  explicación (como el texto legal), con citas literales comprobadas
  (`boe/discrepancias.py` → campo `disc: {t, p}`; cada cita se comprueba en su fuente: norma de `boe/`, tema publicado o ficha del PE guardada en `herramientas/oposicion/fuentes/pe/<ficha>.txt`). Hoy: X31, X44, X60, X96 y P91. Tras regenerar `tests_reales.py`, reincrustar `tests_reales.json` (no versionado) en `oposicion.html`.
- Modo **Repaso (SRS para test)**: SM-2 adaptado a preguntas de cuatro
  opciones (pedido por el usuario): fallada → vuelve en la misma sesión con
  las opciones rebarajadas hasta acertarla y después mañana; dudada → mañana
  y luego el intervalo se acorta (×0,8, mín. 2 días); sabida → 4, 10 días y
  luego × facilidad (tras un fallo, 2 días); facilidad 1,3–2,5; máximo 90
  días; 🔥 rebelde (3+ fallos) sale cada día hasta dos aciertos seguros
  seguidos; se recuerda la opción equivocada. No cambiar sin que lo pida.
- **Opciones siempre barajadas** en cualquier test (la corrección indica la
  letra del examen original). Las preguntas del test real se muestran en
  **pantalla completa**.
- Examen completo: si hay preguntas anuladas, se sustituyen por las de reserva
  por su orden, como en la corrección oficial.
- Al añadir un examen: extraer cuestionario y plantilla del PDF, comprobar la
  plantilla también **sobre su imagen** (transcripción independiente) y, tras
  incrustarlo, volver a comparar las respuestas del HTML publicado con ella.
  Códigos de archivo: L = turno libre, P = promoción interna,
  X = extraordinaria, ST = estabilización.
- **Texto legal de cada pregunta** (campo `ley`: bloques `{t, f, p}`): el
  artículo o apartado LITERAL del texto consolidado del BOE que la resuelve,
  con el dato decisivo en `**negrita**`. Se abre solo al fallar (al acertar,
  plegado). Solo con la norma en las fuentes; si falta, la pregunta va sin
  texto legal y se pide la norma al usuario (nunca de memoria).
  Fuente: la API de datos abiertos del BOE
  (`https://boe.es/datosabiertos/api/legislacion-consolidada/id/<BOE-A-…>/texto`,
  dominio `boe.es` **sin** `www`, que está permitido en la red del entorno).
  Se toma la última versión **vigente** de cada bloque (no las de vigencia futura;
  ver `NO_VIGENTES` en `boe/boe.py`) y se excluyen las notas del BOE
  («Téngase en cuenta…», «Redacción anterior», notas al pie). Antes de
  publicar: dato decisivo literal en la ley y en la opción de la plantilla,
  ningún distractor con todos los datos y prueba de mutación (cambiar la
  respuesta a cualquier otra letra tiene que hacer fallar la comprobación).
  Derecho de la UE (TUE, TFUE, reglamentos): de EUR-Lex (versión consolidada
  cuando exista), con Chromium porque la web tiene un desafío antibots
  (dominios permitidos: `eur-lex.europa.eu` y `*.token.awswaf.com`). Esos
  bloques llevan `f: "CELEX:…"` y se muestran con la etiqueta **DOUE** (no BOE).
- Modo **Examen oficial**: condiciones vigentes del primer ejercicio
  (convocatoria de 2026, BOE-A-2026-24839; antes, BOE-A-2025-26262 con 90 minutos): turno libre, 100 preguntas,
  **100 minutos** y −1/3 (anexo VII, 2.1.1); promoción interna, 100, 100 y −1/4 (anexo VIII, 3.1.1); extraordinaria,
  las del turno libre, porque es su «llamamiento extraordinario» (base 8.7) y no
  tiene condiciones propias (decisión del usuario, 4-10-2026). Los blancos no
  penalizan. La calificación oficial (0-50) depende del mínimo que fije la
  Comisión: no se inventa una conversión.

## Plan de estudio, Registro y cronómetro (`#/plan`, `#/registro`)

Basado en el módulo M100 «Guía de estudio del temario. El sistema» (PDF y vídeo, aportados por el usuario).

- **Plantilla** (`PLAN_DEF` en `oposicion.html`): 6 vueltas; los bloques I-III van en negro en las
  vueltas 3 y 5; las casillas «barradas» (vuelta extra, que se da al terminar toda la vuelta) van
  partidas en dos mitades horizontales. Las casillas guardan **tiempos**, nunca «visto». Los temas
  fusionados (I.1-3, IV.1-3, IV.5-6, IV.11-13, VI.1-2) **solo se fusionan en la plantilla**; el hub
  conserva los 58 temas del programa. No cambiar la matriz de vueltas sin cotejarla con el PDF.
- **Cronómetro** discreto abajo a la izquierda (`crCrear`; petición del usuario): cerrado es un botón ⏱ pequeño y tenue, y
  si corre solo un punto rojo; se abre al tocarlo (hora, Estudiar/Parar y ajustes) y se cierra al tocar fuera; **no se ve**
  en las sesiones a pantalla completa (`body.real-abierto`) aunque siga contando. Cuenta el tema que abres (`cronSeguir`), se
  puede cambiar a mano (tema, vuelta, vuelta extra) y vuelca al registro cada 2 min y al parar o
  cambiar de tema. Estado en `localStorage` (`gestion_hub_cron_v1`); si nadie lo lleva, se cierra
  en el último latido.
- **Datos** (todo en `prog.mapa`, sin SQL nuevo; se sincroniza clave a clave): `REG:<fecha>:<dispositivo>`
  (tiempos del día por casilla; un registro por día y dispositivo para no pisarse), `PLM:<casilla>`
  (ajuste manual), `PLCFG` (vuelta en curso, extra, seguir tema, fecha del examen), `SIM:<n>:<c>`
  (simulacros), `SUP:<examen>:<intento>:<I|II>` y `SUPA:<examen>:<I|II>` (tabla de supuestos).
- **Orden sugerido, Encaje de vueltas y Supuestos** copian las páginas 2, 5 y 6 del PDF. En la tabla de
  encaje, «Vuelta completa 6» dice «2016-15» (posible errata de «2014-15»): se mantiene literal.
- **Guía de estudio**: resumen estructurado de la transcripción, **sin** lo relativo a cómo era y cómo es
  el examen (petición del usuario).
- **Pill «IMPORTANCIA CRÍTICA»** (`CRITICOS`): los temas con recuadro rojo en el orden sugerido.
- **Flashcards de cada tema** (`hubFc`, pestaña Flashcards): por defecto se **deslizan** como en el Test Constitución (derecha = la sabía →
  dominada y sale del mazo; izquierda = no la sabía → al final; arriba = dudé → vuelve a salir 4 tarjetas más adelante), con botones
  ✗ / 🤔 / ✓ siempre visibles y toda la tarjeta pulsable para voltear; el chip «👆 Deslizar» cambia al modo clásico de botones
  (`gestion_hub_fc_modo_v1`). Sin giro 3D: cada cara crece con su contenido. Reutiliza `ceDeslizar`.
- **Constelaciones** en las flashcards: los «art. N» de una tarjeta se enlazan, en el cliente, con el
  texto literal de ese artículo en los apuntes del mismo tema (si el número existe en varias normas,
  hace falta que la tarjeta cite la norma); `CONSTELACIONES` añade artículos relacionados de otros temas.
- Prueba: `herramientas/oposicion/pruebas/plan.js` (con `python3 -m http.server 8765` en la raíz).

## Constitución (`#/ce`) y temas fusionados del módulo M101

- **Temas I.1, I.2 e I.3 (B1T01, B1T02, B1T03) separados**, con el contenido del módulo M101: I.1 estructura, contenido
  (arts. 1 a 55) y reforma; I.2 derechos y deberes, garantías, suspensión y Defensor del Pueblo; I.3 Tribunal
  Constitucional. El contenido se escribe una vez en `herramientas/oposicion/m101/part*.py` y `m101/dividir.py` lo reparte
  (apartados, numeración, remisiones entre temas «→ tema I.2 · III.1», preguntas, flashcards, glosario, hitos);
  `temas/B1T0n.py` solo llama a `dividir.generar(n).publicar()`. Solo la **plantilla del plan** fusiona I.1-3 en una fila.
  `FUSION` (`oposicion.html`) está vacío, pero la lógica sigue por si hace falta; `indice.json` → `retirados` solo se usa
  para quitar temas de los dispositivos (no dejar ids vigentes).
- **Sin duplicados en los apuntes** (petición del usuario; `_limpia` en `m101/dividir.py`): estos tres temas no llevan
  «Repaso por bloques» ni «Preguntas de la guía» (las preguntas están en el test), el mapa no repite «Qué vas a aprender»
  (lo dice su tabla «El hilo del tema»), no hay línea «Qué vas a ver» (el índice lateral ya la da) y un apartado
  «Cuadro…» no lleva «En resumen». Los bloques pueden cerrarse con su «En resumen» (no es obligatorio: un apartado «Cuadro…» ya es el resumen) y el último apartado enlaza con el tema siguiente. Los textos de `dividir.py` que ya usan los códigos nuevos (`s0`) no se pasan por `_remisiones`.
  Esto prevalece sobre «Cierre 1 / Cierre 2» de la plantilla general para estos temas.
- **Estilo de estos temas** (petición del usuario): explicados, no solo esquemas; texto legal literal del BOE
  (`lit`/`c`, comprobado); cuadros comparativos; reglas mnemotécnicas; cierre con cronología e hitos.
  Pills: `{{IMPORTANTE}}` (la guía o el vídeo dicen «importante/atención») y `{{PRESCINDIBLE}}` (no hace falta
  estudiarlo a fondo; con nota). `{{c:<clave>~texto}}` pinta con el color de un título/capítulo de la CE;
  `{{ir:#/ruta|texto}}` es un botón. Fuente nueva `[[M101]]` = guía y vídeo del módulo (no es texto legal).
- **Vídeo M101-02** (TC, Defensor, reforma; transcripción aportada por el usuario): sus reglas de memoria están en I.1 · IV.1.4 y IV.6, I.2 · V.1 (2.4) y I.3 · I.3 y II.2; las notas del propio documento mandan: el PDF/la ley prevalecen sobre el vídeo (Defensor: mayoría **absoluta** del Senado; reforma agravada: la del PDF) y el art. 49 del PDF «con epígrafes» está sin actualizar (se usa el BOE consolidado).
- **Módulo M106** (ampliación del Defensor del Pueblo; PDF aportado por el usuario): ya estaba casi todo en I.2 · V; se añadió la admisión y rechazo de quejas (art. 17 LO 3/1981, I.2 · V.2 apartado 2.7) y dos flashcards. El PDF dice «reelegible»: la LO 3/1981 no lo regula (prevalece la ley, aviso en el mapa de I.2).
- **Descargar apuntes de la Constitución** (botón en `#/ce`, `ceApuntesHTML`/`descargarApuntesCE`): documento A4 generado **de los datos**, así que lo que se añada entra solo: guía y leyenda M103, estructura y reglas M107 (tabla con «inicio + N»), el organigrama de la app (se reutiliza `ceVerOrg` y sus CSS `.og*`), niveles de protección, arts. 1-55 anotados (subrayado, pills, comentarios; **solo si la casilla «🏷️ Incluir las leyendas» está marcada**, sin depender del interruptor de la pantalla) y todos los apartados «Cuadro…» de I.1-I.3 más «Los títulos y sus artículos» y «El Título I por dentro». Lleva la **Constitución completa** (Preámbulo, arts. 1-169 y disposiciones; las anotaciones M103/M107 salen donde las haya y lo que se añada entra solo): la parte dogmática y, en **página nueva**, la parte orgánica (Título II). La estructura (sección 2) y cada mitad del organigrama (dogmática / orgánica, en página nueva, ajustada con `zoom` a su hoja) caben en una página. Comparte `abrirApuntes` con los apuntes de tema.
- **Módulo M107** (repaso de la estructura de la CE; PDF + vídeo): las reglas de memoria van en `m103_datos.py` (`M107_UNIDADES`: una nota por título, capítulo, sección, preámbulo y disposiciones; `M107_ARTS`) → `ce.json` → `m103.m107`, y se ven en `#/ce/texto` con el mismo interruptor (pill 🛡 «nivel de protección» calculado por artículo en `ceNivel`); en I.1 solo la regla «inicio + N = fin» (II.2, 2.1) y las reglas del Título I (II.3, 3.1). Las dos preguntas GACE 2018 del PDF están en los tests (I.1 y I.2) con su `real`.
- **Módulo M103** (lectura y explicación de los arts. 1-52: PDF subrayado + vídeo): vive **solo en `temas/ce.json` → `m103`** (generado por
  `ce_datos.py` desde `herramientas/oposicion/m103_datos.py`; cada frase marcada tiene que ser literal del artículo): pills **«Examen»** (roja, antes 🟧),
  🟥 importante (rojo claro `#fecaca` con subrayado `#f87171`, para que se lea la letra negra; el PDF de la academia lo subraya en amarillo), 🟩 coletilla, 🟧 se limita en excepción y sitio (naranja; el PDF lo subraya en azul; completado con el art. 55.1). **Colores elegidos por el usuario (7-10-2026) para dejar libres el amarillo y el azul de sus resaltados propios**; los códigos internos siguen siendo `am` y `az`, 🌸 ley orgánica, subrayado en el texto y comentario
  de la academia por artículo. Se ve en `#/ce/texto` (botón «🚫 Apagar leyendas» / «🖍 Encender leyendas»: texto limpio sin subrayados, pills ni comentarios; el mismo botón está en el dorso de las tarjetas del Test Constitución; se recuerda en `KEY_M103`) y en el reverso del Test Constitución; el tema I.1 (III.1, 1.1 y 1.2) solo
  explica los niveles y el código de colores y remite a la Constitución. No copiar estas anotaciones en los temas.
- **Si la guía o el vídeo discrepan de la norma vigente, prevalece la norma** y se avisa en el mapa del tema
  (hoy: reforma del 69.3 «19 de mayo de 2026», LO 3/2007 solo parcialmente orgánica, capítulo II del Título I
  = arts. 14 a 38, reelección del Defensor no regulada).
- **Constitución**: `temas/ce.json` (texto literal del BOE consolidado, generado por
  `herramientas/oposicion/ce_datos.py`; su sello va en `indice.json` → `ce`). Los títulos de artículo (arts. 1-52)
  son de la guía M101 (p. 10), NO de la CE; los de 53-55 son un rótulo propio (`propio`). Vistas: texto con
  epígrafes al margen y un color por título/capítulo (`CE_COL`), organigrama (escritorio y móvil) y Test
  Constitución (**arts. 1 a 169**, `CE_TEST_HASTA`; unidades = todos los títulos, capítulos y secciones; en el modo «SRS con botones» las flechas califican con color: → verde «la sabía», ← rojo «no la sabía», ↑ naranja «dudé»; la tarjeta se tiñe igual al deslizar; SRS propio `ceSiguiente`, más corto que el del test real: sabía 2·4·8·14·21 días y luego ×1,3 con máximo de 30; dudé la mitad, mín. 2; no la sabía mañana; dominada = intervalo ≥ 14; lo guardado con más de 30 días vence a los 30 desde el último repaso; clave `CEQ:<n>` en `prog.mapa`; la tarjeta baja al pulsar y gira
  con «Ver artículo»). El test abre primero una **ventana de selección** (qué estudiar: hoy, todas, nuevas,
  rebeldes o 🎲 aleatorio; unidades por color; 10/20/30/todos; barajar) y la sesión va en **pantalla completa** (`.ce-pc`: barra arriba, tarjeta que ocupa el resto —cada cara se desplaza por dentro, nunca se corta— y botones de respuesta siempre visibles abajo; **toda la tarjeta** es pulsable: revela y luego gira entre frente y artículo, sin giro 3D por el iPhone)
  La ventana de selección tiene **modo**: «SRS con botones» o «Flashcards: deslizar» (`cfg.modo`; arrastrar la tarjeta a la derecha =
  la sabía, a la izquierda = no la sabía y vuelve a salir, hacia arriba = dudé (si la cara cabe sin desplazarse; `ceAjustaFija`); mismos filtros, mismo SRS `ceSiguiente`, mismo revelar/girar al tocar; `ceDeslizar`;
  también ← → ↑).   (`CT.cfg` se recuerda en `gestion_hub_ce_test_v1`). Al regenerar el texto: `python3 ce_datos.py`.
- Prueba: `herramientas/oposicion/pruebas/ce.js` y `m101.js`.

## Test de cada tema: preguntas de la academia y de examen real

- **Preguntas «Academia»** (módulos M104 «Test de repaso» y M105 «Test de tema», PDF aportados por el usuario): 52 preguntas en
  `herramientas/oposicion/m101/part12.py` (`AC(...)`), repartidas por `t` entre I.1 (18), I.2 (23) e I.3 (11). Enunciado y opciones
  literales del documento, respuesta de **su clave** (M104: tabla final; M105: tabla final y rojo en las soluciones) comprobada contra
  el texto vigente (`T.q` exige fragmentos literales); la explicación es la solución del documento (artículo citado, literal
  verificado) y sale **siempre**, acierte o falle. Campo `ac` = «M105 · pregunta 12»; chip **🎓 Academia** en la selección del test.
  Si el documento cita mal un artículo o la clave se ha quedado corta, va un `⚠` en la explicación y **prevalece la norma**
  (hoy: M104 14 y 16 citan 159.6 y 159.3, son 159.1 y 159.4; M105 27 y 32, tras la reforma de 2026 del art. 69.3).
- **Preguntas retenidas del test de un tema** (`retenida: "motivo"`, `AC(..., retenida=…)` en `m101/part12.py`): la pregunta queda en los datos pero **fuera del test** (`qsTest`). Hoy ninguna: M105 27 y 32 se **reescribieron actualizadas** a la reforma de 2026 (art. 69.3) como «M105 · pregunta 27 (actualizada…)», «32 (actualizada: reforma de 2024)» y «32 (actualizada: última reforma)»; el resto de preguntas de la academia sigue literal del documento.
- **Literales parciales con «[…]»** (`plantilla.ELISION`, lo activa `m101/dividir.py`): cuando `lit()` omite párrafos del artículo, lo marca con una línea «[…]». Marcas «Examen» con pista `en` (regex sobre el título de la unidad) cuando un artículo se cita en varias unidades; `marcas_examen.EXCLUIR` lista las marcas heurísticas duplicadas que no deben volver a crearse.
- **I.3 · I.4 Organización del Tribunal** (arts. 6-15 y 23 LOTC) y los apartados de requerimiento previo sobre tratados, recurso previo contra Estatutos, conflictos negativos y alcance de las sentencias (arts. 38.2-3, 40, 93) son **ampliación de la guía** (la dicen los apuntes): el epígrafe oficial incluye «organización» y el test lo pregunta.
- **Preguntas del test real global en cada tema** (`realesDeTema`): las de `tests-reales` cuyo `tema` es el del tema (I.1, I.2, I.3;
  no anuladas ni retenidas) entran en «📋 De examen real» y en «Todas», con su texto legal y su discrepancia. Su progreso es **propio
  del tema** (`B1T0n:q:<hash>`), independiente del test real global (`R:<examen>:<n>`): lo que se conteste en un sitio no cambia el
  otro. Corregido: L1 (nombre del Título I) y P51 (art. 9.3) pasan a I.1.
- El test de un tema (herramienta «Test» del lector) se abre en **pantalla completa** (`.panel.completo`, petición del usuario; oculta el cronómetro mientras está abierto).
- Prueba: `herramientas/oposicion/pruebas/test_academia.js`.

## Estética de los apuntes (lector y PDF)

- **Tablas más anchas que la pantalla** (móvil vertical): `.ap-cuerpo .tabla-wrap` se **desliza en horizontal** (`overflow-x:auto`) y lleva la pista «↔ Desliza para ver más columnas» hasta que se desliza (clase `desliza`, puesta por JS). En el PDF no se desliza (`overflow:visible`).

- Petición del usuario: apuntes limpios y visuales, con conceptos en escala de colores. Recuadros con etiqueta (`CJ_CSS` en `oposicion.html`, común al lector y al PDF): `+>` **Concepto clave** (azul), `!>` **Atención examen** (rojo), `@> **▸ En resumen.**` **Síntesis** (amarillo), `?>` **Ojo** (ámbar), `@> **▸ Dónde estamos.**` guía (gris). `&>` = **esquema de procedimiento** (pasos numerados con un color por institución; véase «Tema II.1 y módulo M108»). `~>` = **mapa conceptual** (`~> Título`, `~> # Raíz`, una rama por línea `Rama | descripción | subcaja`); I.1-I.3 lo generan solo de la tabla «El hilo del tema» (`_con_mapa` en `m101/dividir.py`).
- Los términos del glosario salen solos como «Concepto clave» al empezar su apartado (`conConceptos`, máx. 2 por apartado). Tablas con cabecera azul y filas alternas; subtítulos de artículo (`###`) con la misma tipografía que los subapartados; los títulos de apartado de la lista (01 Mapa del tema…) usan la tipografía del título de la cabecera, sin serif (peticiones del usuario).
- Reformas de la CE (I.1 · I.2): los textos de cada reforma (exposición de motivos, preámbulo, artículo único) van en **violeta** (`lit-ref`, se detecta por el título del bloque) y el artículo definitivo en el color normal; `^>` = «Cómo era antes» (resumen propio, sin citar el texto anterior, para no confundirlo con el redactado vigente).
- Los códigos de fuente pueden llevar dígitos (`[[M101]]`).

## Tema II.1 (B2T01) y módulo M108

- **Módulo M108** (guía de estudio y vídeo del tema II.1; PDF y transcripción aportados por el usuario): fuente `[[M108]]`
  (no es texto legal). El texto del PDF está en `herramientas/oposicion/m108/guia.txt` y `temas/B2T01.py` comprueba contra él
  cada cita (`cg()`) y cada celda de sus cuadros (`tabla(..., ver=...)`, `TRAT`). Ojo: el cuadro impreso dice «Procedimiento **de**
  alerta temprana» y la capa de texto del PDF no; se compara con la variante sin «de».
- **Orden de los apuntes = índice de la guía** (petición del usuario, 6-10-2026): cinco bloques, los de la guía. I La Unión Europea: antecedentes
  (I.1 Schuman y Día de Europa) · II Objetivos y naturaleza jurídica. Los Tratados originarios y modificativos (II.1 naturaleza jurídica; II.2 art. 1;
  II.3 valores, art. 2; II.4 objetivos, art. 3; II.5 Tratados originarios y modificativos, con el cuadro maestro) · III El TUE y el TFUE (III.1 origen y
  estructura; III.2 arts. 4 y 5; III.3 art. 6; III.4 art. 7 y mayoría cualificada; III.5 art. 8; III.6 arts. 9 a 12; III.7 disposiciones finales y revisión, art. 48;
  III.8 TFUE) · IV El proceso de ampliación (IV.1 art. 49 y Copenhague; IV.2 art. 50; IV.3 ampliaciones, retiradas y candidaturas) · V Las cooperaciones reforzadas
  (V.1 concepto y condiciones, art. 20 TUE y arts. 326 a 328; V.2 arts. 329 a 331; V.3 arts. 332 a 334). Los cuadros, el cuadro maestro y los esquemas están en el
  punto de la guía al que pertenecen. **Ajustado a la guía y sin duplicados** (petición del usuario, 6-10-2026): cada punto abre con **el texto de la guía** reescrito y
  precisado con la norma (`N1`, `N2`, `N3` en `B2T01.py`; I.1 · 1.1, II.2 · 2.1, II.5 · 5.1, y los de II.1) y se quitó lo que no está en la guía o repetía otra cosa: CED y Mesina,
  preámbulo del TUE, la historia de cada Tratado de las fichas del PE (la dan el cuadro y la guía), la tabla de fechas que repetía el cuadro, los arts. 52, 54 y 55,
  el cuadro «Consejo / Consejo Europeo» (queda la regla del vídeo), TFUE 8.2-8.3, el proceso de adhesión «en la práctica» y la tabla de ampliaciones de la ficha del PE
  (la da la guía). Las remisiones a lo retirado se redirigen en `REMAP_U`/`REMAP_A`. **Cómo se genera:** `temas/B2T01.py` escribe las unidades con su numeración de trabajo y `temas/B2T01_indice.py` (`PLAN`)
  las reordena y renumera según este índice y reasigna todas las remisiones («→ III.2.4»), el glosario y la cronología; `OMITIR` retira unidades, `PARCHES` retoca su texto;
  las remisiones sin flecha («en el bloque IV», «en **III.7**») se corrigen a mano en `BARE`. Los ids de apartado (`s7`, `s10b`…) son estables: los destinos de `CM_IR` y `ESQUEMAS` en `oposicion.html` apuntan a
  ellos (II.5 = `s7`, III.4 = `s6`, III.7 = `s10b`, IV.1 = `s13`, IV.2 = `s15`, V.1 = `s16`, V.2 = `s18`). El art. 48 vive en III.7 y los arts. 4 a 8 en III.2 a III.5.
- **Esquemas de procedimiento**: marcador `&>` (`&> Título` y un paso por línea `Actor + Actor | qué hace | regla`; `↳ Actor | …` es una
  alternativa del paso anterior). Un color por institución (Consejo Europeo azul, Consejo verde, Comisión rojo, Parlamento Europeo morado,
  Parlamentos nacionales azul oscuro, Estados gris, Alto Representante rosa, BCE naranja). Son de elaboración propia a partir de los artículos
  y de los esquemas de la guía; en el generador, `flujo(titulo, *pasos)`. Salen también en el PDF.
- **Si la guía o el vídeo discrepan de la norma, prevalece la norma** y va un `?>` con el aviso. Hoy: mayoría cualificada del art. 7
  (art. 354 TFUE → 238.3.b, 72 %), Schengen (el cuadro y la ficha del PE lo sitúan en Ámsterdam; el vídeo, en Maastricht), «originarios»
  (la guía cuenta París, Roma y Maastricht; la ficha 1.1.1 del PE, solo París y Roma), rúbrica de la 1.ª parte del TFUE («Principios», no
  «Disposiciones comunes»), «candidato potencial» (Kosovo) y que los tratados de adhesión «no modifican» los Tratados (art. 49).
  El estado de las candidaturas es **REVISAR** (cambia).
- **Cuadro maestro interactivo** (III.4 · 4.3): marcador `@@cuadro tratados_ue@@` → `cuadroHTML()` (datos en `CUADROS`, `oposicion.html`): réplica de la tabla de la guía con sus rowspans y colores; **cada casilla lleva al apartado o tema del que habla** (`data-go="TEMA:apartado"`, destinos en `CM_IR`) y «⛶ Ampliar» la abre a pantalla completa con zoom, arrastre y Esc. Sustituye a la imagen. Para otro cuadro: añadir su clave a `CUADROS` y usar el marcador.
- **Esquemas de procedimiento interactivos**: los 13 esquemas de la guía están como **SVG vectorial** generado del PDF (`herramientas/oposicion/m108/esquemas_svg.py` → `temas/img/m108/<clave>.svg` + `esquemas.json`, incrustado en `ESQUEMAS` de `oposicion.html`) con el marcador `@@esquema <clave>@@`: réplica exacta (cajas, flechas, colores), **casillas clicables** (cada caja lleva al tema de su institución o al apartado del procedimiento), «⛶ Ampliar» a pantalla completa con zoom y botón en la barra lateral («Esquemas de procedimiento»).  En B2T01 ya no hay versión en pasos `&>` (se quitó para no duplicar; el marcador `&>` sigue disponible para otros temas).
- **Teclado**: ← → ↑ en las flashcards (la sabía / no la sabía / dudé), → en el test (siguiente pregunta ya contestada) y espacio (gira la tarjeta) funcionan sin tener el foco en la tarjeta.
- **Preguntas de la guía** (`QG` en `B2T01.py`; 3, que la guía da como de examen oficial pero sin convocatoria): van al test del tema con
  `ac = "M108 · pregunta n"` (chip 🎓 Academia) y **no** al test real global (no hay convocatoria que citar).

## Revisión de los exámenes oficiales contra los apuntes (6-10-2026)

- Se cotejaron las preguntas de L, P y X de 2025 que caen en los cuatro temas encendidos (I.1-I.3 y II.1) y las no etiquetadas (`tema` vacío) que son de esas normas con lo desarrollado. Faltaba y se añadió: Preámbulo y fórmula de promulgación (I.1 · II.1, X3), art. 30 LO 3/1981 y plazo de un mes (I.2 · V.2 · 2.8, X5), art. 27.2 LOTC y qué puede declararse inconstitucional (I.3 · II.1 · 1.1, X9) y arts. 2 a 6 TFUE, categorías de competencias (II.1 · III.2 · 2.4, L28, P8 y P19). Cada vez que se añada un examen, repetir este cotejo para los temas encendidos.
- Las preguntas L28, P8 y P19 (art. 3 TFUE) siguen **sin `tema`** en `tests-reales`: no se sabe con seguridad si son de II.1 o de otro tema de la UE; hasta que el usuario lo diga, no se etiquetan.

## Pill roja «Examen» (petición del usuario, 6-10-2026)

- `{{EXAMEN}}` → pill con **fondo rojo y letras blancas** «Examen» (`.pill-exa`, app y PDF; misma pill en `#/ce/texto` para los artículos que la academia da como preguntados en examen oficial, `m103.arts[n].exam`).
- Se pone en los **artículos o cuestiones muy preguntados o preguntados con frecuencia**, siempre con su motivo en la línea que acompaña a la pill: (a) la academia lo da como preguntado en examen oficial (M103) o como «muy preguntado / casi todos los años» (valoración de la guía, p. ej. M108); (b) hay pregunta en los exámenes oficiales aportados (L, P, X de 2025, con n.º de pregunta). **No se marca nada sin una de esas dos fuentes** y la frecuencia real solo se conoce con esos datos: cuando el usuario aporte más exámenes, revisar las marcas.
- En los generadores: `T.marcar_examen([(clave, nota), …])` antes de `publicar()` (`plantilla.py`); `clave` = regex sobre el título de una unidad (`### N.M título`) o `sec:<id>` para un apartado entero; si no hay exactamente una unidad, el generador se detiene. Hoy: B1T01, B1T02, B1T03 (`temas/B1T0n.py`) y B2T01 (final de `temas/B2T01.py`).

- **Pulsar la pill (o su frase) abre un diálogo** con la pregunta, las cuatro opciones y la respuesta de la plantilla de cada examen citado (petición del usuario, 7-10-2026). El generador escribe `{{EXAMEN:L24.48,P24.3}}` (código de examen + n.º de pregunta; `formatear` → `.pill-exa[data-ex]`; `abrirExamenRefs` en `oposicion.html`). Las de 2025 (L, P, X) salen de `tests-reales`; las anteriores, de `temas/examenes_previos.json`, que genera `herramientas/oposicion/previos_datos.py DIR_TXT` con **solo las preguntas citadas por el registro** (rehacerlo cada vez que `gace_marcas.py --aplicar` añada marcas, y regenerar los temas). Los apartados de supuestos y la primera parte del 2.º ejercicio van como `SP.<conv>.<I|II|P>.<n>` (`L25`, `LP24`, `X24`, `LP22`, `X22`, `L19`): el diálogo muestra el **enunciado literal de la cuestión** (`supuestos` en `examenes_previos.json`, lo extrae `previos_supuestos.py` de los PDF) y avisa de que no hay plantilla oficial; para un 2.º ejercicio nuevo, añadir su fuente a `FUENTES` de `previos_supuestos.py` y su etiqueta a `CONV` de `Tema._marcas_examen`. Las pills sin referencias (notas manuales de `marcar_examen`) no son pulsables. Prueba: `pruebas/pill_examen.js`.

### Registro permanente de marcas «Examen» en TODOS los temas (petición del usuario, 6-10-2026)

- **Regla:** cada pregunta de los exámenes oficiales (test de L, P y X y los **supuestos prácticos del 2.º ejercicio**, con su **respuesta correcta**) deja una pill «Examen» en el artículo o en la teoría que la resuelve, **en el tema que corresponde aunque esté apagado** (o aún sin apuntes). Se aplica a todos los temas desarrollados (`temas/*.json`).
- **Las marcas NO se borran nunca.** Viven en `herramientas/oposicion/marcas_examen.json` (registro aditivo). Cuando el usuario sube el temario de la academia de un tema y se regenera, las marcas **se reubican solas** donde toque: las de artículo (`k` + `bloque`) por el texto literal del artículo (`lit()` registra dónde se cita en `plantilla.LITS`), las de teoría (`clave`) por el título de la unidad o `sec:<id>`. Si al reorganizar un tema una `clave` deja de existir, **hay que cambiarla** en `marcas_examen_manuales.py` (no quitar la marca). Lo que un tema todavía no desarrolla queda **pendiente** en el registro y se coloca cuando exista (`NIBLO_SIN_SITIO=<fichero>` al generar lista las pendientes).
- **Cómo se alimenta:** `python3 marcas_examen.py [--lits DIR]` (en `herramientas/oposicion`) lee `tests_reales.json` + `boe/leyes25L/P/X.py` y añade marcas por (tema del test, norma, bloque); las preguntas sin `tema` van a su tema por `ASIGNA` (o a `SIN_TEMA` si no hay seguridad: hoy ET arts. 48 y 49 y RD 126/2026, preguntas P24, X47 y P25, a la espera de que el usuario diga el tema); lo que no es un artículo citado (teoría, datos, planes) y los **supuestos** van a mano en `marcas_examen_manuales.py` (`M(...)` y `S(...)`, con la cuestión y el apartado del supuesto). `Tema._marcas_examen` (en `publicar()`) las coloca y fusiona con las marcas manuales de `T.marcar_examen`. **Cada examen nuevo que suba el usuario:** añadirlo a `tests_reales.json`/`leyesYYX.py` y repetir `marcas_examen.py`; para los supuestos, anotar el artículo de cada apartado **solo si el texto de la norma lo confirma** (se comprueba contra `boe/`).
- Las respuestas de los supuestos no tienen plantilla oficial: la marca apunta al artículo que resuelve cada apartado según la norma vigente del repositorio, no a una «clave» de la convocatoria; revisar si el usuario aporta una solución oficial.

#### Exámenes anteriores a 2025 (ampliación del registro, 6-10-2026)

- Fuente: `GACE_examenes_enlaces_2.html` (aportado por el usuario) con los enlaces de sede.inap.gob.es y www.inap.es; se bajan los PDF a una carpeta de trabajo (no al repo) y se leen con `herramientas/oposicion/gace_historico.py` (`pymupdf` → `.txt`; cuestionario + plantilla → `{n, q, o, c}`).
- Cubiertos (test, 1.er ejercicio): **2024** (L, P), **2022** (L, P, E), **2019** (L, P, E, E extraordinario) y, desde www.inap.es (7-10-2026), **2013, 2011 y 2008** (L, P; códigos `L13/P13/L11/P11/L08/P08`). Códigos de convocatoria en las marcas: `L24`, `P24`, `L22`, `P22`, `ST22`, `L19`, `P19`, `ST19`, `STX19` (nombres en `NOM`, `plantilla.py`). Supuestos (2.º ejercicio): **2024**, 2025 y, con la primera parte (5 preguntas) en 2019, **2019 L** y **2022** (L/P y extraordinario L), mapeados a mano apartado a apartado con `SX(...)` en `marcas_examen_manuales.py` (solo artículos que la norma vigente confirma; pendientes de revisar: 2019 P/E y 2022 extraordinario P, cuyo texto difiere).
- **Vigencia de los exámenes antiguos** (7-10-2026, petición del usuario): el GACE-L 2008 se revisó pregunta a pregunta contra la norma vigente (`L08(...)` en `marcas_examen_manuales.py`): solo se marcan las que **siguen teniendo la misma respuesta hoy**; se dejan fuera las de normas derogadas o cambiadas (LOFAGE, Ley 30/1992, Ley 30/2007, plazos de la LPAC, retribuciones, planes y datos de 2008). Hacer lo mismo con 2011, 2013 y los exámenes antiguos que se añadan. `gace_historico.py` quita los pies de página pegados a la última opción (`PIE`); repasar si un examen nuevo trae otro formato.
- **No cubiertos todavía:** 2018, 2010 y 2009 (PDF escaneados, sin capa de texto; haría falta OCR), 2022 extraordinario L y P (solo plantilla, sin cuestionario), los supuestos de 2008 a 2013 (escaneados salvo 2008 P) y 2009 P (sin plantilla). Para 2008-2013 `gace_marcas.py` no ubica por texto las preguntas que citan normas derogadas (LOFAGE, Ley 30/1992, LCSP 30/2007…) ni las de LCSP (la vigente no es la de entonces).
- `gace_marcas.py DIR_TXT DIR_LITS [--aplicar]`: una marca solo si (a) el enunciado cita «artículo N» y una norma que está en `boe/` (se ubica en el tema que cita ese artículo literal), o (b) sin cita, la respuesta correcta está casi entera (≥ 80-90 % de sus palabras clave) en un artículo ya citado en los apuntes, con ventaja clara (se excluyen preámbulos, sentencias, planes y órdenes contables). **Normas derogadas o no incluidas en `boe/` (p. ej. la Ley 30/1992) no se marcan.** Es heurístico: revisar a mano las marcas dudosas. `DIR_LITS` = volcados `NIBLO_LITS=<fichero>` de cada generador.
- Nota técnica: `plantilla.py` recorta `sys.argv`; los scripts que lo importen deben guardar `ARGV = sys.argv[:]` antes.

## Programa de la convocatoria de 2026 (petición del usuario, 30-11-2026)

- El programa del hub es el del **anexo VII de BOE-A-2026-24839** (`PROGRAMA_REF`, `EPIGRAFES` literales). Frente al de 2025
  (BOE-A-2025-26262): III.1 pierde «La Administración electrónica. Acceso electrónico de los ciudadanos a los servicios públicos»;
  **IV.1 = antiguos IV.1 + IV.2**; los antiguos IV.3-IV.12 pasan a **IV.2-IV.11**; **IV.12 es nuevo** (administración electrónica
  y «Asistentes de inteligencia artificial en el puesto de trabajo. Uso responsable y riesgos»); IV.13 igual. El resto, idéntico
  (salvo mayúsculas y el nombre del IV Convenio colectivo único en V.7).
- **Los ids NO siguen la numeración en el bloque IV** (el progreso, los resaltados, los registros del plan y los archivos van por id):
  `TEMAS_PROGRAMA` lleva `id` fijo: IV.1 = B4T01, IV.2-IV.11 = B4T03-B4T12, **IV.12 = B4T14**, IV.13 = B4T13. Nunca construir un id
  con la posición (`ID_POR_CODIGO`, `porPrograma`/`ORDEN_TEMA` para ordenar; `tema_id` en `marcas_examen.py`).
- **B4T02 (la ley) vive dentro de B4T01** como bloques IV a VII (apartados con prefijo `L`, mapa y cierre propios). Su generador sigue:
  `Tema.publicar()` llama a `programa2026.py` (`adaptar`: epígrafe y número del tema 2026 y remisiones «tema IV.N»; idempotente con
  `programa: "2026"`), guarda B4T02 en `herramientas/oposicion/partes/B4T02.json` y lo une a B4T01 al publicar B4T01 (`fusionar`).
  Para regenerar IV.1: primero `temas/B4T02.py`, luego `temas/B4T01.py`. `indice.json` → `retirados: ["B4T02"]`. En la app,
  `migrarPartes` copia a B4T01 el progreso guardado con claves `B4T02:*` (gana la marca más reciente).
- Plan de estudio: la plantilla del módulo M100 no tiene el tema nuevo; va en su propia fila («12. Administración electrónica.
  Asistentes de IA», sin barras) y en el orden sugerido en «Nuevo 2026». Las filas del bloque IV conservan su id (y sus tiempos).
- Tests reales: etiquetas del bloque IV renumeradas; P102, P103 y X102 (RD 203/2021) pasan de III.1 a IV.12.
- Los apuntes de los generadores siguen citando la numeración de 2025 **dentro** de cada tema (bloques); las remisiones a otros
  temas («tema IV.N») las reescribe `adaptar`. Prueba: `herramientas/oposicion/pruebas/programa2026.js`.

## Etiqueta «⚠ Posible cambio» (petición del usuario, 30-11-2026)

- Pill naranja en las tarjetas de los temas y tarjeta «Posible cambio normativo · vigilar el BOE» en la ficha (`CAMBIO_LEG`, `pillCambio`, `fichaCambio` en `oposicion.html`) para los temas cuya normativa el **programa electoral del PP** («Reconstrucción Nacional», elecciones generales del 29-11-2026) anuncia cambiar; cada tema lista las medidas con su número. Es una alerta, no contenido: se sigue estudiando la norma vigente.
- Lectura **parcial**: medidas 1 a 142 (pp. 12-40); la sección 4 (pp. 41-55) y el programa de Vox no se revisaron. Revisar la lista cuando haya Gobierno (investidura) y, sobre todo, cuando se publiquen las leyes en el BOE (entonces se actualizan los apuntes y se quita la etiqueta del tema).

## Temas encendidos y apagados

- Cada tema está **encendido** (tarjeta en color) o **apagado** (tarjeta en gris, con la etiqueta «⏻ Apagado») en las tarjetas de los bloques; sirve para saber cuáles se han completado (petición del usuario). El usuario lo cambia con el botón de la parte de arriba de **Progreso** (herramienta del lector del tema); se guarda como `TON:<id>` en `prog.mapa` y se sincroniza.
- **Estado por defecto** (lo que pide el usuario que se encienda o apague «en bloque»): `temas/indice.json` → `apagados` (lista de ids) y `apagadosSello` (ISO). B4T14 (IV.12, nuevo) se añadió apagado sin cambiar el sello. Para encender o apagar temas a petición: editar `apagados` **y poner un `apagadosSello` nuevo** (así se descartan los interruptores del usuario anteriores a ese sello y el cambio llega a todos sus dispositivos); no tocar el sello de los temas. Hoy: todos apagados salvo B1T01, B1T02, B1T03 (I.1 a I.3) y B2T01 (II.1) (5-10-2026). `temaEncendido`, `alternarTema`, `tarjetaTema` en `oposicion.html`.

## Marcar apartados como repasados

- En la lista de apartados del lector, cada uno lleva solo un **tic redondo** (gris; verde y relleno al marcarlo; vuelve a gris al pulsar de nuevo), sin el texto «Marcar como repasada», para no ocupar espacio (petición del usuario). Misma función: `data-rep`, clave `id:sec:<apartado>`.

## Flashcards, test, glosario, mapas y cronología (petición del usuario, 5-10-2026)

- **Flashcards** del tema: se abren como **tarjeta centrada** (`.panel.centrado`, no barra lateral); cara trasera oscurecida para el texto blanco; `**negrita**` se pinta (`negE`); al deslizar, la tarjeta se tiñe de **rojo** (izquierda), **verde** (derecha) o **ámbar** (arriba).
- **Test** del tema: pantalla completa con la pregunta **centrada**, enunciado sobre tarjeta de color con texto blanco y opciones en tarjetas blancas.
- **Glosario global** (`hubGlosario(c, ambito, temas, actual)`): en el panel de un tema muestra los términos de **todos** los temas con el filtro «Este tema / Todos los temas»; el botón **＋ Añadir** guarda términos propios en `prog.mapa` (`<tema>:glu:<marca>` con `{t, d}`; se sincronizan, se pueden quitar con 🗑). I.1-I.3 tienen glosario ampliado en `m101/part13.py` (cada definición se comprueba literal contra el artículo).
- **Colores**: `PALETA`/`colorDe()` dan un color distinto por rama de los mapas conceptuales (`~>`, `panelMapa`) y por categoría en cronología y glosario (app y PDF).
- **PDF de apuntes**: usa el **color del bloque** (`BAC`, mismo que `--accent`; `--ac`/`--ac-d`), cuerpo a 10 pt, Glosario y Cronología en **página nueva**, filas de tabla que no se parten (las tablas de más de 6 filas sí pueden partirse entre filas), sin `.cuerpo` vacío y con el título de bloque, «SECCIÓN n» y su primer subtítulo en un mismo bloque (`.enc`) para que no queden títulos huérfanos al final de página.

## Barra lateral del tema

- Diseño actual (petición del usuario, 5-10-2026): título y eyebrow sin subrayado grueso, buscador en píldora con lupa, progreso fino, herramientas en **lista** (icono en cápsula + nombre + ›) en vez de tarjetas, «Práctica activa» como grupo con punto de color, índice con línea guía a la izquierda. Es el mismo HTML (`htmlLateral`) que la hoja «Buscar y herramientas» del móvil; solo cambia el CSS.

## Abrir un tema

- Un tema **desarrollado** (con apuntes) se abre **directamente en el lector** (`#/tema/<id>` redirige a `#/tema/<id>/leer`); la ficha con el programa, las fuentes y la vigencia queda aparte, en el botón «Ficha y fuentes» del lector (`#/tema/<id>/ficha`), para que no meta ruido al entrar (petición del usuario). Un tema sin apuntes sigue abriendo la ficha. «Atrás» en el lector vuelve al bloque. La cabecera del lector (degradado del color del bloque con texto blanco; la barra lateral lleva el mismo color más atenuado) lleva **solo el título oficial del tema** (epígrafe literal de la convocatoria, `epigrafeDe`) y los botones; sin bloque, código, subtítulo ni etiquetas (petición del usuario).

## Descargar apuntes (botón en cada tema)

- Botón «⬇ Descargar apuntes» en la ficha y en el lector de cada tema desarrollado (`data-apuntes`).
  `apuntesHTML(id)` genera un documento A4 (sin los bloques «Lectura profunda de los artículos…», para no incluir la Constitución completa: los artículos de estudio van en cada apartado y la lectura profunda sigue en la app) con el estilo de los temas de ejemplo (portada, índice,
  «SECCIÓN n», recuadros, tablas, glosario, cronología e hitos; **sin** preguntas de repaso, a petición del usuario) usando
  `formatear()`; se abre en una pestaña y lanza «Imprimir → Guardar como PDF» (sin librerías). Si el
  navegador bloquea la ventana, baja un `.html`. Cabecera y pie con `@page` (Chrome/Edge).
- **Maquetación del PDF** (petición del usuario): el índice ocupa **solo la portada** (altura fija, índice compacto);
  **nunca** títulos ni tablas huérfanos: los títulos van con lo que sigue, los párrafos que introducen una tabla, cita o
  lista no se separan de ella, las tablas de hasta 14 filas no se parten (`apCuida`) y las largas repiten la cabecera.
  Para ahorrar páginas, las secciones **no** empiezan en página nueva (solo la 1.ª) y el PDF omite las ayudas de navegación
  de la app («Dónde estamos», «Qué vas a ver», «→ Siguiente», `apSinNav`).
  **Sin duplicados** (`apLimpia`): no entran «Repaso por bloques» ni «Preguntas de la guía» (repiten los cuadros y los
  «En resumen»); un apartado «Cuadro…» pierde su «En resumen» (el cuadro ya es el resumen); se quitan los botones de la
  app y «Las etiquetas de los apuntes» del mapa. En la app todo se mantiene.
  La portada **no** lleva altura fija ni hay dos saltos de página seguidos: con otro papel o márgenes del cuadro de impresión
  una altura fija desbordaba y dejaba páginas en blanco. Probar también con `Letter` y márgenes grandes.
  Tipografía para A4: cuerpo 9,2 pt, literales 8,9 pt, tablas 8,4 pt, márgenes 18/15/16 mm (el A4 es el papel por defecto).
  La barra superior lleva «← Volver a la app» (cierra la pestaña si la abrió la app; si no —PWA, ventana bloqueada, archivo
  descargado— navega a `#/tema/<id>`).
  Al tocar el CSS (`APUNTES_CSS`), regenerar los PDF con `pruebas/apuntes.js` y revisar portada y saltos de página.
- Prueba: `herramientas/oposicion/pruebas/apuntes.js` (genera también el PDF con Chromium).

## Estudio avanzado: datos, repaso rápido y «Detecta el cambio» (petición del usuario, 6-10-2026)

- **`#/datos/<pestaña>`** («Datos de estudio», botón en el inicio; `renderDatos` en `oposicion.html`): **plazos y mayorías** (todas las casillas «Plazos y mayorías» de las fichas, con filtro), **frecuencia en examen** (pills `{{EXAMEN:…}}` por apartado, calor), **mis errores** y **vigencia**. Todo se calcula en el cliente de los apuntes ya cargados; no hay datos nuevos.
- **Errores por tipo** (`tipoError`, `registrarError`): al fallar un test de tema, aleatorio, test real o «Detecta el cambio» se compara la redacción correcta con la elegida y se clasifica la diferencia (mayoría > plazo > cifra > órgano > otro). Claves en `prog.mapa`: `ERRT:<tipo>` (`{n}`) y `ERRL` (últimos 40 fallos). Heurístico: revisar `RE_MAY/RE_PLAZO/RE_ORG` si clasifica mal.
- **Herramientas del lector**: ⚡ **Repaso rápido** (`panelRapido`: «Atención examen», «Ojo en el examen», «Plazos y mayorías», pills «Examen» y «En resumen» de cada apartado), 🔍 **Detecta el cambio** (`panelCambio`: frases de los bloques `>` de **BOE y DOUE**, la mitad con un plazo, mayoría u órgano alterado por `mutaciones`; las versiones alteradas se fabrican en el cliente, nunca se guardan ni se presentan como texto legal) y 🕒 **Vigencia y revisión**.
- **Vigencia** (última auditoría completa de I.1-I.3 y II.1: 9-10-2026): `temas/indice.json` → `verificados` = `{id: "AAAA-MM-DD"}` con la fecha de la **última auditoría** contra la norma. **Actualizarlo cada vez que se audite un tema.** Pasados 90 días (`DIAS_CADUCA`) se pide revisar; los apartados con «REVISAR» o «Dato **cambiante**» se listan como datos que caducan.
- Prueba: `herramientas/oposicion/pruebas/estudio.js`.

## Resaltados en la Constitución (`#/ce/texto`; petición del usuario, 7-10-2026)

- Mismos colores y barra que en los apuntes (el **amarillo es de subrayador**, `#ffe600` al 50 % con letra oscura, a petición del usuario; `RES_COLORES`, `pintarBarraResaltar`, el último color se recuerda en `KEY_RES_COLOR`): se selecciona texto de un artículo, de una disposición, del preámbulo o de la fórmula final y se elige color; pulsar un resaltado abre un **menú** (`abrirMenuRes`, `#menu-res`) con los 5 colores (el actual marcado) para cambiarlo y «🗑 Quitar»; vale igual en los apuntes de los temas. **La barra de resaltar y este menú salen por DEBAJO del texto** (`posBajoSel`; en iOS el menú del sistema «Copiar / Consultar / Traducir» sale por encima de la selección y tapaba la barra); solo van arriba si abajo no cabe. Claves `CE:res:<hash>` en `prog.mapa` con `{sec, x, col}` (`sec` = `a<n>`, `d<i>`, `pre`, `firma`, atributo `data-cer`); se sincronizan. Código: `cePintarRes`, `seleccionEnCE`, `#barra-resaltar-ce`. Van al PDF «Descargar apuntes» de la Constitución si la casilla «🖍️ Incluir mis resaltados» está marcada (`ceApuntesConResaltados`).
- **Casillas junto a «⬇ Descargar apuntes»** (`#/ce`; `data-ce-pdf`, se recuerdan en `gestion_hub_ce_pdf_v1`; por defecto ambas marcadas): «🖍️ Incluir mis resaltados» y «🏷️ Incluir las leyendas» (subrayados, pills y comentarios de la academia M103/M107 y la sección «Cómo estudiar los artículos 1 a 52»). Con las leyendas apagadas el texto sale limpio y las secciones se renumeran; la estructura, el organigrama y los niveles de protección se mantienen. `ceApuntesHTML({res, ley})`.
- **Tamaño del texto** (petición del usuario, 7-10-2026): deslizador «A ▬ A» 80-200 % junto a «Descargar apuntes» en `#/ce` (`#ce-fs`) y botones **A− / A+** en la tarjeta de «Memorizar» (`data-ce-fs`, sirven también en pantalla completa). Factor `--ce-k` en `:root` (`ceFsPon`, se recuerda en `gestion_hub_ce_fs_v1`) que multiplica el tamaño del texto de los artículos, el preámbulo y las tarjetas de «Memorizar» (`calc(15px * var(--ce-k, 1))`). No afecta al Test Constitución ni al PDF.
- **Nombre de cada artículo como titular de periódico** (petición del usuario, 7-12-2026; `.ce-rub` en `#/ce/texto`): serif negrita (Charter/Georgia), 24 px (22 en móvil) multiplicados por `--ce-k`, interlineado prieto y `text-wrap:balance`; columna del margen a 250 px.
- Pruebas: `herramientas/oposicion/pruebas/ce_resaltar.js` y `ce_pdf.js`. `ce_tamano.js`.

## Constitución · pestaña «🧠 Memorizar» (`#/ce/memorizar`; petición del usuario, 6-10-2026)

- **Tres niveles por artículo (1-169), cada uno con su calendario de repaso** (`cemCalificar`, mismo SRS `ceSiguiente` que el Test Constitución; claves `CEM:<art>:<u|t|x>` en `prog.mapa`): 📍 ubicación (título, capítulo, sección), 🏷️ de qué va (etiqueta, en las dos direcciones al azar) y 📜 texto.
- **Texto con huecos progresivos** (`cemClozeHTML`, `cemOcultas`): etapa 0 (≈20 % de las palabras clave ocultas), 1 (≈45 %, incluye las anteriores), 2 (solo iniciales) y 3 (recitado escrito, comparado con el artículo por subsecuencia común de palabras en `cemComparar`: rojo = lo olvidado, sugiere ✗/🤔/✓ con 85 % y 97 %). En automático la etapa sube con los aciertos (`r` del nivel texto); se puede fijar. Las palabras ocultas son heurísticas (≥ 5 letras o números, sin palabras vacías), no las marcas M103.
- **Etiquetas «de qué va»**: arts. 1-52 = guía M101 (p. 10); **arts. 53-169 = etiquetas propias** redactadas del texto literal (`PROPIAS` en `ce_datos.py`, `propio: true`; la app las marca «etiqueta propia»). Revisar si la academia aporta sus propios títulos.
- **Orden aleatorio** (`cfg.barajar`, casilla «🔀 Orden aleatorio» en Practicar, se recuerda en `gestion_hub_ce_mem_v1`): primero se eligen las tarjetas que tocan (y se recorta a 10/15/20/30) y después se mezcla el orden; sin ella salen por artículo. «Al azar» en «Cuáles» ya elige y mezcla.
- **Pantalla completa** al practicar (`cfg.pc`; botón «⛶ Pantalla completa»/«✕ Cerrar» en la tarjeta y casilla en la selección): capa fija `#cem-pc` (`.real-full.cem-pc`, oculta el cronómetro con `body.real-abierto`) más la API de pantalla completa donde exista (no en iPhone); tarjeta que ocupa todo, cuerpo desplazable y botones de respuesta siempre visibles. Se cierra al terminar, al cambiar de pestaña o de ruta (`cemSalirPC`).
- **Tablero** (169 casillas por título, tres barras por casilla: sin empezar / flojo / en curso / dominado ≥ 14 días) y **mini-juegos** (`JUEGOS`: ubica el artículo, rango de una unidad, artículo ↔ tema, ordenar títulos o capítulos). Los juegos no alteran el SRS.
- **Tarjeta tipo flashcard** (petición del usuario, 7-12-2026; CSS `.cem-card`, `.cem-face`, `.cem-dorso`): tarjeta redondeada con franja de color arriba, cara central con el número o el texto, respuesta en un panel aparte y botones grandes; el color es **neutro hasta revelar** (no da pistas del título) y después el del título o capítulo (`--mc`). En móvil, cabecera compacta (⛶ sin texto) y márgenes menores.
- Prueba: `herramientas/oposicion/pruebas/ce_memorizar.js`.
