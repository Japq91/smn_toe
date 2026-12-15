--[[
Corre DESPUES de --citeproc. Las citas \citealp{} llegan marcadas con el
prefijo "ALP@" (tools/prep.py) y se renderizan como "[ALP@ Autor, año]";
aqui se quitan el marcador y los corchetes: "Autor, año", como natbib.
]]

local function es_alp(cite)
  for _, c in ipairs(cite.citations) do
    if pandoc.utils.stringify(c.prefix):match("ALP@") then return true end
  end
  return false
end

function Cite(cite)
  if not es_alp(cite) then return nil end
  local c = cite.content
  -- quitar el marcador y el espacio que le sigue
  local out = pandoc.Inlines{}
  local saltar_espacio = false
  for _, il in ipairs(c) do
    if il.t == "Str" and il.text:match("ALP@") then
      il.text = il.text:gsub("ALP@", "")
      saltar_espacio = (il.text == "" or il.text == "[")
      if il.text ~= "" then out:insert(il) end
    elseif saltar_espacio and il.t == "Space" then
      saltar_espacio = false
    else
      saltar_espacio = false
      out:insert(il)
    end
  end
  -- quitar "[" inicial y "]" final
  if #out > 0 and out[1].t == "Str" then
    out[1].text = out[1].text:gsub("^%[", "")
    if out[1].text == "" then out:remove(1) end
  end
  if #out > 0 and out[#out].t == "Str" then
    out[#out].text = out[#out].text:gsub("%]$", "")
    if out[#out].text == "" then out:remove(#out) end
  end
  for _, c2 in ipairs(cite.citations) do c2.prefix = pandoc.Inlines{} end
  cite.content = out
  return cite
end
