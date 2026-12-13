-- pandoc filter: drop images, keep their alt text only if it carries words
function Image(el)
  local alt = pandoc.utils.stringify(el.caption or el.c[2] or {})
  if alt ~= nil and alt:match("%a%a%a") then
    return pandoc.Emph({pandoc.Str("[figure: " .. alt .. "]")})
  end
  return {}
end

-- tables: gfm drops complex ones, so write each row as "cell | cell" lines (keeps before/after pairs)
function Table(tbl)
  local out = pandoc.List()
  local function row(r)
    local cells = pandoc.List()
    for _, c in ipairs(r.cells) do
      local s = pandoc.utils.stringify(pandoc.utils.blocks_to_inlines(c.contents, {pandoc.Str(" / ")}))
      if s:match("%S") then cells:insert(s) end
    end
    if #cells > 0 then out:insert({pandoc.Plain({pandoc.Str(table.concat(cells, " | "))})}) end
  end
  for _, r in ipairs(tbl.head.rows) do row(r) end
  for _, b in ipairs(tbl.bodies) do
    for _, r in ipairs(b.head) do row(r) end
    for _, r in ipairs(b.body) do row(r) end
  end
  if #out == 0 then return {} end
  return pandoc.BulletList(out)
end
