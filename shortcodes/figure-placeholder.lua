-- Figure placeholder in LaTeX-draft style: gray box with crossed diagonals
-- and the caption "Figure placeholder: <description>".
-- (Named figure-placeholder because Quarto has a built-in `placeholder`.)
-- Usage in a page:  {{< figure-placeholder "Specimen of *Hyles* or *Rhodafra*" >}}
-- Aspect ratio and colors: .fig-placeholder rules in styles/site.scss.

local function escape_attr(s)
  return (s:gsub("&", "&amp;"):gsub('"', "&quot;"):gsub("<", "&lt;"):gsub(">", "&gt;"))
end

return {
  ["figure-placeholder"] = function(args)
    if #args < 1 or pandoc.utils.stringify(args[1]) == "" then
      error("figure-placeholder shortcode: a description is required, e.g. {{< figure-placeholder \"Aphid gall\" >}}")
    end
    local source = pandoc.utils.stringify(args[1])
    local doc = pandoc.read(source, "markdown")
    local plain = pandoc.utils.stringify(doc)
    local caption = pandoc.write(doc, "html"):gsub("^%s*<p>", ""):gsub("</p>%s*$", "")
    local html = string.format(
      '<!-- TODO: replace placeholder with image: %s -->\n' ..
      '<figure class="fig-placeholder">' ..
      '<div class="fig-placeholder-box" role="img" aria-label="Figure placeholder: %s"></div>' ..
      '<figcaption>Figure placeholder: %s</figcaption></figure>',
      escape_attr(plain), escape_attr(plain), caption)
    return pandoc.RawBlock("html", html)
  end
}
