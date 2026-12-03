-- Profile and contact buttons (GitHub, ORCID, Google Scholar, email) built
-- from the `person:` values in _quarto.yml, so links are defined once.
-- Usage:
--   {{< social-links >}}              icon + label buttons (Home page)
--   {{< social-links compact=true >}} icon-only buttons with accessible names (footer)
-- Icons: Bootstrap Icons (already shipped by Quarto) and an inline ORCID iD mark.

local ORCID_SVG = '<svg class="social-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' ..
  '<circle cx="12" cy="12" r="11" fill="currentColor"/>' ..
  '<text x="12" y="16" text-anchor="middle" font-size="10.5" font-weight="700" ' ..
  'font-family="Arial, Helvetica, sans-serif" class="social-icon-text">iD</text></svg>'

local LINKS = {
  { key = "github",  label = "GitHub",         icon = '<i class="bi bi-github" aria-hidden="true"></i>' },
  { key = "orcid",   label = "ORCID",          icon = ORCID_SVG },
  { key = "scholar", label = "Google Scholar", icon = '<i class="bi bi-mortarboard-fill" aria-hidden="true"></i>' },
  { key = "email",   label = "Email",          icon = '<i class="bi bi-envelope-fill" aria-hidden="true"></i>', mailto = true },
}

local function escape_attr(s)
  return (s:gsub("&", "&amp;"):gsub('"', "&quot;"):gsub("<", "&lt;"):gsub(">", "&gt;"))
end

return {
  ["social-links"] = function(args, kwargs, meta)
    local person = meta["person"]
    if person == nil then
      error("social-links shortcode: `person:` is missing in _quarto.yml")
    end
    local compact = pandoc.utils.stringify(kwargs["compact"] or "") == "true"
    local items = {}
    for _, link in ipairs(LINKS) do
      local value = person[link.key] and pandoc.utils.stringify(person[link.key]) or ""
      if value == "" then
        error("social-links shortcode: `person." .. link.key .. "` is missing in _quarto.yml")
      end
      local href = link.mailto and ("mailto:" .. value) or value
      local text = compact
        and ('<span class="visually-hidden">' .. link.label .. '</span>')
        or ('<span>' .. link.label .. '</span>')
      local title = compact and (' title="' .. link.label .. '"') or ""
      table.insert(items, string.format('<a class="social-btn" href="%s"%s>%s%s</a>',
        escape_attr(href), title, link.icon, text))
    end
    local cls = compact and "social-links social-links-compact" or "social-links"
    return pandoc.RawInline("html", string.format(
      '<span class="%s" role="list">%s</span>', cls,
      table.concat((function()
        local wrapped = {}
        for _, a in ipairs(items) do table.insert(wrapped, '<span role="listitem">' .. a .. '</span>') end
        return wrapped
      end)(), "")))
  end
}
