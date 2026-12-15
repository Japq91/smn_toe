--[[
Filtro de pandoc (LaTeX -> docx) para el informe del Entregable 1.

Corre ANTES de --citeproc. Hace:
  * numeracion de figuras, cuadros y ecuaciones con campos de Word
    (SEQ Figura / SEQ Cuadro) y marcadores, para que las referencias
    cruzadas (Figura N, Cuadro N) sean campos REF nativos;
  * referencias a secciones -> numero + hipervinculo al titulo;
  * ecuaciones numeradas: OMML centrado con el numero (N) al margen derecho;
  * subfiguras apiladas con su subtitulo (a)/(b);
  * portada, indice general (campo TOC), indices de figuras y de cuadros
    (con los titulos cortos de \caption[..]{..}) y saltos de seccion.
Los marcadores PORTADA-WORD, INDICE-*-WORD, SALTO-WORD y REFERENCIAS-WORD
los pone tools/prep.py, que tambien deja en src/word.json (metadato
datos_word) la portada leida del .tex, la alineacion de las columnas de
cada cuadro y los conteos de figuras, cuadros y ecuaciones del original.
Si pandoc pierde alguno, se avisa con "AVISO (informe.lua)".
]]

local stringify = pandoc.utils.stringify

-- ------------------------------------------------------------------
-- utilidades
-- ------------------------------------------------------------------
local function esc(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"))
end

-- nombre de marcador valido para Word (letras, digitos y _; <= 40)
local function bm(id)
  local s = id:gsub("[^%w_]", "_")
  return s:sub(1, 40)
end

local function raw(xml) return pandoc.RawInline("openxml", xml) end
local function rawb(xml) return pandoc.RawBlock("openxml", xml) end

local bm_id = 9000
local function nuevo_bm_id()
  bm_id = bm_id + 1
  return bm_id
end

-- campo complejo de Word con resultado en cache
local function campo(instr, resultado, rpr)
  rpr = rpr or ""
  return '<w:r>' .. rpr .. '<w:fldChar w:fldCharType="begin"/></w:r>'
      .. '<w:r>' .. rpr .. '<w:instrText xml:space="preserve"> ' .. esc(instr) .. ' </w:instrText></w:r>'
      .. '<w:r>' .. rpr .. '<w:fldChar w:fldCharType="separate"/></w:r>'
      .. '<w:r>' .. rpr .. '<w:t xml:space="preserve">' .. esc(resultado) .. '</w:t></w:r>'
      .. '<w:r>' .. rpr .. '<w:fldChar w:fldCharType="end"/></w:r>'
end

local function marcado(nombre, xml)
  local id = nuevo_bm_id()
  return '<w:bookmarkStart w:id="' .. id .. '" w:name="' .. nombre .. '"/>'
      .. xml .. '<w:bookmarkEnd w:id="' .. id .. '"/>'
end

local function entero(x)
  return string.format("%d", math.floor(tonumber(x) or 0))
end

local function aviso(msg)
  io.stderr:write("   AVISO (informe.lua): " .. msg .. "\n")
end

-- datos de tools/prep.py (src/word.json)
local datos = {portada = {}, alineaciones = {}, conteos = {}}
local function cargar_datos(meta)
  local ruta = meta.datos_word and stringify(meta.datos_word)
  local f = ruta and io.open(ruta, "r")
  if not f then
    aviso("no se encontro word.json (" .. tostring(ruta) .. "): sin portada ni conteos")
    return
  end
  datos = pandoc.json.decode(f:read("a"), false)
  f:close()
end

local function run(texto, rpr)
  return '<w:r>' .. (rpr and ('<w:rPr>' .. rpr .. '</w:rPr>') or '')
      .. '<w:t xml:space="preserve">' .. esc(texto) .. '</w:t></w:r>'
end

local function con_estilo(estilo, bloques)
  return pandoc.Div(bloques, pandoc.Attr("", {}, {{"custom-style", estilo}}))
end

-- ------------------------------------------------------------------
-- 1a pasada: numeracion (orden del documento)
-- ------------------------------------------------------------------
local num = {}            -- etiqueta LaTeX -> numero ("3", "3.1", ...)
local tipo = {}           -- etiqueta -> "fig" | "tab" | "eq" | "sec"
local secs = {0, 0, 0, 0}
local cont = {fig = 0, tab = 0, eq = 0}
local cabeceras = {}      -- para el indice: {nivel, numero, texto, marcador}
local figuras, cuadros = {}, {}
local h_anon = 0
-- anexo (\appendix): secciones A, A.1, ...; figuras/cuadros con prefijo
local en_anexo = false
local n_fig, n_tab = 0, 0           -- numero visible (se reinicia en el anexo)
local pref = {fig = "", tab = ""}
local hnum = {}                     -- numero de cada titulo, en orden

local function numero_titulo(h)
  if h.classes:includes("unnumbered") then return nil end
  if h.level > #secs then return nil end
  secs[h.level] = secs[h.level] + 1
  for k = h.level + 1, #secs do secs[k] = 0 end
  local partes = {}
  for k = 1, h.level do partes[#partes + 1] = tostring(secs[k]) end
  if en_anexo then partes[1] = string.char(64 + secs[1]) end
  return table.concat(partes, ".")
end

local function entrar_anexo()
  en_anexo = true
  local a = datos.anexo or {}
  secs = {0, 0, 0, 0}
  pref.fig, pref.tab = a.figura or "", a.cuadro or ""
  if a.reinicia_figura then n_fig = 0 end
  if a.reinicia_cuadro then n_tab = 0 end
end

local function etiqueta_eq(tex)
  return tex:match("\\label{([^}]*)}")
end

local function primera_pasada(doc)
  doc:walk({
    traverse = "topdown",
    Para = function(p)
      if stringify(p) == "ANEXO-WORD" then entrar_anexo() end
    end,
    Header = function(h)
      local numero = numero_titulo(h)
      hnum[#hnum + 1] = numero or false
      if h.identifier ~= "" and numero then
        num[h.identifier] = numero
        tipo[h.identifier] = "sec"
      end
    end,
    Figure = function(f)
      cont.fig = cont.fig + 1
      n_fig = n_fig + 1
      if f.identifier ~= "" then
        num[f.identifier] = pref.fig .. tostring(n_fig)
        tipo[f.identifier] = "fig"
      end
      return nil, false          -- no contar las subfiguras
    end,
    Div = function(d)
      if d.identifier:match("^tab:") then
        cont.tab = cont.tab + 1
        n_tab = n_tab + 1
        num[d.identifier] = pref.tab .. tostring(n_tab)
        tipo[d.identifier] = "tab"
      end
    end,
    Math = function(m)
      if m.mathtype == "DisplayMath" and m.text:match("\\begin{equation}") then
        cont.eq = cont.eq + 1
        local lab = etiqueta_eq(m.text)
        if lab then
          num[lab] = tostring(cont.eq)
          tipo[lab] = "eq"
        end
      end
    end,
  })
end

-- ------------------------------------------------------------------
-- 2a pasada: transformaciones
-- ------------------------------------------------------------------
local seq_reiniciado = {}
local function prefijo_leyenda(nombre_seq, etiqueta, numero)
  -- "Figura <N>:" con N = campo SEQ dentro de un marcador "Ref_..."
  -- (en el anexo: "Figura A<N>:", el prefijo dentro del marcador y el
  -- SEQ reiniciado en la primera figura/cuadro del anexo)
  local p, n = tostring(numero):match("^(%D*)(%d+)$")
  p, n = p or "", n or numero
  local instr = "SEQ " .. nombre_seq .. " \\* ARABIC"
  if p ~= "" and not seq_reiniciado[nombre_seq] then
    seq_reiniciado[nombre_seq] = true
    local a = datos.anexo or {}
    local reinicia = (nombre_seq == "Figura" and a.reinicia_figura)
        or (nombre_seq == "Cuadro" and a.reinicia_cuadro)
    if reinicia then instr = instr .. " \\r " .. n end
  end
  return raw(run(nombre_seq .. " ")
      .. marcado("Ref_" .. bm(etiqueta), (p ~= "" and run(p) or "") .. campo(instr, n))
      .. run(":"))
end

local function texto_corto(caption)
  if caption.short and #caption.short > 0 then
    return stringify(caption.short)
  end
  return stringify(caption.long)
end

-- referencia cruzada: \ref{...}
local function referencia(link)
  local lab = link.attributes["reference"]
  if not lab then return nil end
  local n = num[lab]
  if not n then
    io.stderr:write("[informe.lua] AVISO: etiqueta sin resolver: " .. lab .. "\n")
    return pandoc.Str("??")
  end
  local t = tipo[lab]
  if t == "fig" or t == "tab" or t == "eq" then
    -- campo REF al numero de la leyenda (o de la ecuacion)
    return raw(campo("REF Ref_" .. bm(lab) .. " \\h", n))
  end
  return pandoc.Link(pandoc.Inlines(n), "#" .. bm(lab))
end

local function imagenes_de(bloques)
  local out = {}
  for _, b in ipairs(bloques) do
    b:walk({Image = function(img) out[#out + 1] = img end})
  end
  return out
end

local function figura(f)
  local n = num[f.identifier] or "?"
  local bloques = {}
  local letra = string.byte("a")
  local subfiguras = false
  for _, b in ipairs(f.content) do
    if b.t == "Figure" then
      subfiguras = true
      local imgs = imagenes_de(b.content)
      bloques[#bloques + 1] = con_estilo("Captioned Figure", {pandoc.Para(imgs)})
      if #b.caption.long > 0 then
        local sub = pandoc.Inlines{pandoc.Str("(" .. string.char(letra) .. ")"), pandoc.Space()}
        sub:extend(pandoc.utils.blocks_to_inlines(b.caption.long))
        bloques[#bloques + 1] = con_estilo("Subfigure Caption", {pandoc.Para(sub)})
        letra = letra + 1
      end
    end
  end
  if not subfiguras then
    bloques[#bloques + 1] = con_estilo("Captioned Figure", {pandoc.Para(imagenes_de(f.content))})
  end
  local ley = pandoc.Inlines{prefijo_leyenda("Figura", f.identifier, n), pandoc.Space()}
  ley:extend(pandoc.utils.blocks_to_inlines(f.caption.long))
  bloques[#bloques + 1] = con_estilo("Image Caption", {pandoc.Para(ley)})
  figuras[#figuras + 1] = {n, texto_corto(f.caption), "Ref_" .. bm(f.identifier)}
  return pandoc.Div(bloques)
end

-- Anchos de columna: los del original (prep.py los pasa a fracciones del
-- ancho de texto), pero ninguna columna mas angosta que su palabra mas
-- larga: Calibri es mas ancha que Latin Modern \small y las columnas
-- cortas ("Codigo", "Modelos") se partian. Lo que falta se toma de las
-- columnas con holgura, en proporcion a ella.
local ANCHO_CM, CM_LETRA, CM_MARGEN = 16.0, 0.22, 0.35
local ALIN = {r = "AlignRight", c = "AlignCenter"}

local function ajustar_columnas(t, alin)
  local cs = t.colspecs
  local n = #cs
  local w, minw, total, sin = {}, {}, 0, 0
  for i, c in ipairs(cs) do
    minw[i] = 0
    if type(c[2]) == "number" and c[2] > 0 then
      w[i] = c[2]; total = total + c[2]
    else
      sin = sin + 1
    end
  end
  for i = 1, n do
    if not w[i] then w[i] = math.max(1 - total, 0.1 * sin) / sin end
  end
  local function filas(rows)
    for _, r in ipairs(rows) do
      local col = 1
      for _, cell in ipairs(r.cells) do
        if col <= n and cell.col_span == 1 then
          for palabra in stringify(cell.contents):gmatch("%S+") do
            local cm = (utf8.len(palabra) or #palabra) * CM_LETRA + CM_MARGEN
            minw[col] = math.max(minw[col], math.min(cm, 0.3 * ANCHO_CM) / ANCHO_CM)
          end
        end
        col = col + cell.col_span
      end
    end
  end
  filas(t.head.rows)
  for _, b in ipairs(t.bodies) do filas(b.head); filas(b.body) end
  filas(t.foot.rows)
  local deficit, holgura = 0, 0
  for i = 1, n do
    if w[i] < minw[i] then deficit = deficit + minw[i] - w[i]
    else holgura = holgura + w[i] - minw[i] end
  end
  if deficit > 0 then
    local f = holgura > 0 and math.min(deficit / holgura, 1) or 0
    for i = 1, n do
      if w[i] < minw[i] then w[i] = minw[i] else w[i] = w[i] - (w[i] - minw[i]) * f end
    end
  end
  local suma = 0
  for i = 1, n do suma = suma + w[i] end
  for i = 1, n do
    local a = alin and ALIN[alin[i]] or cs[i][1]
    cs[i] = {a, suma > 1 and w[i] / suma or w[i]}
  end
  t.colspecs = cs
  return t
end

local function cuadro(d)
  local lab = d.identifier
  local n = num[lab]
  local res = d:walk({
    Table = function(t)
      local ley = pandoc.Inlines{prefijo_leyenda("Cuadro", lab, n), pandoc.Space()}
      ley:extend(pandoc.utils.blocks_to_inlines(t.caption.long))
      cuadros[#cuadros + 1] = {n, texto_corto(t.caption), "Ref_" .. bm(lab)}
      t.caption.long = {pandoc.Plain(ley)}
      t.caption.short = nil
      return ajustar_columnas(t, (datos.alineaciones or {})[lab])
    end,
  })
  res.identifier = ""
  return res
end

-- Parrafo con ecuaciones numeradas: se parte en texto / ecuacion / texto
local function parrafo(p)
  local tiene = false
  for _, il in ipairs(p.content) do
    if il.t == "Math" and il.mathtype == "DisplayMath" and il.text:match("\\begin{equation}") then
      tiene = true
    end
  end
  if not tiene then return nil end
  local out, actual = {}, pandoc.Inlines{}
  local function cerrar()
    -- quitar espacios sobrantes en los bordes
    while #actual > 0 and (actual[1].t == "SoftBreak" or actual[1].t == "Space") do actual:remove(1) end
    while #actual > 0 and (actual[#actual].t == "SoftBreak" or actual[#actual].t == "Space") do actual:remove(#actual) end
    if #actual > 0 then out[#out + 1] = pandoc.Para(actual) end
    actual = pandoc.Inlines{}
  end
  for _, il in ipairs(p.content) do
    if il.t == "Math" and il.mathtype == "DisplayMath" and il.text:match("\\begin{equation}") then
      cerrar()
      local lab = etiqueta_eq(il.text) or ("eq_" .. tostring(#out))
      local n = num[lab] or "?"
      local tex = il.text:gsub("\\begin{equation}", ""):gsub("\\end{equation}", "")
                         :gsub("\\label{[^}]*}", "")
      tex = tex:gsub("^%s+", ""):gsub("%s+$", "")
      out[#out + 1] = con_estilo("Ecuacion numerada", {pandoc.Para({
        raw("<w:r><w:tab/></w:r>"),
        pandoc.Math("InlineMath", "\\displaystyle " .. tex),
        raw("<w:r><w:tab/></w:r>" .. run("(")
            .. marcado("Ref_" .. bm(lab), run(n)) .. run(")")),
      })})
    else
      actual:insert(il)
    end
  end
  cerrar()
  return out
end

-- ------------------------------------------------------------------
-- portada e indices (OpenXML)
-- ------------------------------------------------------------------
local function p_xml(texto, opts)
  opts = opts or {}
  local ppr = '<w:jc w:val="center"/><w:spacing w:before="' .. (opts.antes or 0)
      .. '" w:after="' .. (opts.despues or 0) .. '"/>'
  local rpr = ""
  if opts.negrita then rpr = rpr .. "<w:b/><w:bCs/>" end
  if opts.tam then rpr = rpr .. '<w:sz w:val="' .. opts.tam .. '"/><w:szCs w:val="' .. opts.tam .. '"/>' end
  local runs = {}
  local primero = true
  for linea in (texto .. "\n"):gmatch("(.-)\n") do
    if not primero then runs[#runs + 1] = "<w:r><w:br/></w:r>" end
    runs[#runs + 1] = run(linea, rpr)
    primero = false
  end
  return '<w:p><w:pPr><w:pStyle w:val="Normal"/>' .. ppr .. '</w:pPr>' .. table.concat(runs) .. '</w:p>'
end

local function filete(ancho, antes)
  -- linea horizontal: borde inferior de un parrafo vacio
  local sangria = math.floor((1 - ancho) / 2 * 9072)
  return '<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="000000"/></w:pBdr>'
      .. '<w:spacing w:before="' .. (antes or 0) .. '" w:after="0"/>'
      .. '<w:ind w:left="' .. sangria .. '" w:right="' .. sangria .. '"/>'
      .. '<w:rPr><w:sz w:val="4"/></w:rPr></w:pPr></w:p>'
end

local function portada()
  local x = {}
  for _, it in ipairs(datos.portada or {}) do
    if it.tipo == "filete" then
      x[#x + 1] = filete(tonumber(it.ancho) or 1, entero(it.antes))
    else
      x[#x + 1] = p_xml(it.texto, {negrita = it.negrita == true, antes = entero(it.antes),
          tam = type(it.tam) == "number" and entero(it.tam) or nil})
    end
  end
  -- fin de la seccion de portada (sin encabezado); ver tools/postproc.py
  x[#x + 1] = '<w:p><w:pPr><w:sectPr><w:titlePg/></w:sectPr></w:pPr></w:p>'
  return rawb(table.concat(x, "\n"))
end

local function titulo_indice(texto)
  return '<w:p><w:pPr><w:pStyle w:val="TOCHeading"/></w:pPr>' .. run(texto) .. '</w:p>'
end

local function pageref(marcador)
  -- resultado vacio: Word/LibreOffice lo calculan al actualizar campos
  return campo("PAGEREF " .. marcador .. " \\h", "")
end

local function indice_general()
  local x = {titulo_indice("Índice")}
  for i, c in ipairs(cabeceras) do
    local nivel, numero, texto, marcador = c[1], c[2], c[3], c[4]
    local p = '<w:p><w:pPr><w:pStyle w:val="TOC' .. nivel .. '"/></w:pPr>'
    if i == 1 then
      p = p .. '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
          .. '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-3" \\h \\z \\u </w:instrText></w:r>'
          .. '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
    end
    p = p .. '<w:hyperlink w:anchor="' .. marcador .. '" w:history="1">'
        .. run((numero and (numero .. "  ") or "") .. texto)
        .. '<w:r><w:tab/></w:r>' .. pageref(marcador) .. '</w:hyperlink>'
    if i == #cabeceras then
      p = p .. '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
    end
    x[#x + 1] = p .. '</w:p>'
  end
  x[#x + 1] = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
  return rawb(table.concat(x, "\n"))
end

-- Indices de figuras y cuadros: lista estatica con los titulos cortos
-- (como \listoffigures) y numero de pagina por campo PAGEREF.
local function indice_lista(titulo, items)
  local x = {titulo_indice(titulo)}
  for _, it in ipairs(items) do
    x[#x + 1] = '<w:p><w:pPr><w:pStyle w:val="TablaFigs"/></w:pPr>'
        .. '<w:hyperlink w:anchor="' .. it[3] .. '" w:history="1">'
        .. run(it[1] .. ".") .. '<w:r><w:tab/></w:r>' .. run(it[2])
        .. '<w:r><w:tab/></w:r>' .. pageref(it[3]) .. '</w:hyperlink></w:p>'
  end
  return rawb(table.concat(x, "\n"))
end

-- fin de la seccion preliminar (romanos); tools/postproc.py completa el sectPr
local SALTO_SECCION = rawb('<w:p><w:pPr><w:sectPr><w:pgNumType w:fmt="lowerRoman" w:start="1"/>'
    .. '</w:sectPr></w:pPr></w:p>')

-- ------------------------------------------------------------------
function Pandoc(doc)
  cargar_datos(doc.meta)
  primera_pasada(doc)

  -- titulos: identificadores validos como marcadores de Word + indice
  local i_h = 0
  doc = doc:walk({
    traverse = "topdown",
    Header = function(h)
      i_h = i_h + 1
      local numero = hnum[i_h] or nil
      if numero and numero:match("^%a") then
        -- anexo: pandoc numeraria "7"; el numero va como texto
        h.classes:insert("unnumbered")
        local c = pandoc.Inlines{pandoc.Str(numero), pandoc.Space()}
        c:extend(h.content)
        h.content = c
      end
      if h.identifier ~= "" and num[h.identifier] then
        h.identifier = bm(h.identifier)
      else
        h_anon = h_anon + 1
        h.identifier = "h_" .. h_anon
      end
      if h.level <= 3 then
        cabeceras[#cabeceras + 1] = {h.level, numero, stringify(h.content), h.identifier}
      end
      return h
    end,
  })

  doc = doc:walk({
    traverse = "topdown",
    Figure = function(f) return figura(f), false end,
    Div = function(d)
      if d.identifier:match("^tab:") then return cuadro(d) end
    end,
  })
  doc = doc:walk({
    Link = function(l)
      if l.attributes["reference-type"] then return referencia(l) end
    end,
    Para = parrafo,
  })

  -- marcadores de prep.py
  local bloques = pandoc.Blocks{}
  local ultimo_indice = nil
  local caja = nil            -- {titulo, bloques} mientras se lee un recuadro
  for _, b in ipairs(doc.blocks) do
    local s = (b.t == "Para" or b.t == "Plain") and stringify(b) or nil
    local nombre_caja = s and s:match("^CAJA%-INICIO%-WORD%-(%w+)$")
    if nombre_caja then
      caja = {((datos.cajas or {})[nombre_caja]) or "", pandoc.Blocks{}}
    elseif s == "CAJA-FIN-WORD" then
      local x = pandoc.Blocks{}
      if caja and caja[1] ~= "" then
        x:insert(con_estilo("Recuadro titulo", {pandoc.Para(pandoc.Inlines(caja[1]))}))
      end
      if caja then x:insert(con_estilo("Recuadro", caja[2])) end
      bloques:extend(x)
      caja = nil
    elseif caja then
      caja[2]:insert(b)
    elseif s == "ANEXO-WORD" then
      -- nada: solo cambia la numeracion
    elseif s == "PORTADA-WORD" then
      bloques:insert(portada())
    elseif s == "INDICE-WORD" then
      bloques:insert(indice_general())
    elseif s == "INDICE-FIGURAS-WORD" then
      bloques:insert(indice_lista("Índice de figuras", figuras))
    elseif s == "INDICE-CUADROS-WORD" then
      bloques:insert(indice_lista("Índice de cuadros", cuadros))
    elseif s == "SALTO-WORD" then
      bloques:insert(rawb('<w:p><w:r><w:br w:type="page"/></w:r></w:p>'))
    elseif s == "REFERENCIAS-WORD" then
      bloques:insert(pandoc.Div({}, pandoc.Attr("refs")))
    else
      bloques:insert(b)
    end
    if s and s:match("^INDICE.*%-WORD$") then ultimo_indice = #bloques end
  end
  -- fin de la parte preliminar (romanos) tras el ultimo indice
  if ultimo_indice then bloques:insert(ultimo_indice + 1, SALTO_SECCION) end
  doc.blocks = bloques

  -- pandoc descarta sin avisar lo que no entiende (p. ej. una tabla con un
  -- tipo de columna nuevo): se comparan los conteos con los del .tex
  local c = datos.conteos or {}
  for _, k in ipairs({{"figuras", "fig"}, {"cuadros", "tab"}, {"ecuaciones", "eq"}}) do
    local esperado = tonumber(c[k[1]])
    if esperado and esperado ~= cont[k[2]] then
      aviso(string.format("el .tex tiene %d %s y el Word %d: pandoc perdio o no reconocio "
          .. "alguno (revisar macros o tipos de columna nuevos en tools/prep.py)",
          esperado, k[1], cont[k[2]]))
    end
  end
  io.stderr:write(string.format("[informe.lua] figuras=%d cuadros=%d ecuaciones=%d titulos=%d\n",
      cont.fig, cont.tab, cont.eq, #cabeceras))
  return doc
end
