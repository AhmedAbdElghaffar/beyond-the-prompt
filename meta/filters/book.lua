--[[
book.lua — one filter for the website (html) and the PDF (typst).

1. Links: repository paths written in the text, as `labkit/labs/lab-04-agent-and-mcp.md`
   or `tracks/track-05-rag-and-enterprise-knowledge.md`, become links.
   - Pages that are part of the website (book, labs, tracks, tutor) link to the page.
   - Everything else (code, docs, configs) links to the file on GitHub.
   - In the PDF every link is absolute (website or GitHub).
2. Chapter openers: a progress bar ("Chapter N of 12") after each chapter title,
   and on the website an empty role banner that site/assets/roles.js fills in.
3. "Wider view" sections become collapsible on the website.
4. Chapter 0's title block is dropped (the website home page and the PDF cover carry it).

Environment variables (set by meta/scripts/build.sh):
  BTP_REPO   owner/name of the GitHub repository (default AhmedAbdElghaffar/beyond-the-prompt)
  BTP_PDF    "1" when building the PDF from the combined file
  BTP_ROOT   repository root (needed for the PDF, which is built in _build/pdf)
]]

local LAST_CHAPTER = 12
local repo = os.getenv("BTP_REPO") or "AhmedAbdElghaffar/beyond-the-prompt"
local owner, name = repo:match("^([^/]+)/(.+)$")
local GH_BLOB = "https://github.com/" .. repo .. "/blob/main/"
local GH_TREE = "https://github.com/" .. repo .. "/tree/main/"
local SITE = "https://" .. owner:lower() .. ".github.io/" .. name .. "/"
local is_pdf = os.getenv("BTP_PDF") == "1" or quarto.doc.is_format("typst")
local is_html = quarto.doc.is_format("html")

local project_dir = os.getenv("BTP_ROOT") or (quarto.project and quarto.project.directory) or "."
local cur_rel = ""   -- repo-relative path of the current file, e.g. "book/04-Agents-Tools-and-MCP.md"
if not is_pdf and quarto.doc.input_file then
  local f = quarto.doc.input_file
  if f:sub(1, #project_dir) == project_dir then f = f:sub(#project_dir + 2) end
  cur_rel = f
end
local cur_dir = cur_rel:match("^(.*)/[^/]*$") or ""

local ROOT_DIRS = { book = true, labkit = true, tracks = true, tutor = true, site = true, meta = true, [".github"] = true }
local ROOT_FILES = { ["README.md"] = true, ["CONTRIBUTING.md"] = true, ["CHANGELOG.md"] = true,
  ["LICENSE"] = true, ["SECURITY.md"] = true, ["CODE_OF_CONDUCT.md"] = true }

local function exists(rel)
  local f = io.open(project_dir .. "/" .. rel, "r")
  if f then f:close() return true end
  return false
end

local function normalize(path)
  local out = {}
  for part in path:gmatch("[^/]+") do
    if part == ".." then table.remove(out)
    elseif part ~= "." then table.insert(out, part) end
  end
  return table.concat(out, "/")
end

-- Turn a path as written in a document into a repo-relative path, or nil.
local function to_repo_path(p)
  if p:match("^%a+:") or p:match("^#") or p == "" then return nil end
  local first = p:match("^([^/]+)/")
  if first and ROOT_DIRS[first] then return normalize(p) end
  if ROOT_FILES[p] then return p end
  if not p:find("..", 1, true) and exists("book/" .. p) and p:match("%.md$") then return "book/" .. p end
  if cur_dir ~= "" then
    local cand = normalize(cur_dir .. "/" .. p)
    if cand:find("*", 1, true) or exists(cand) or exists(cand .. "/.") then return cand end
  end
  return nil
end

local function is_page(rel)
  return rel:match("^book/[^/]+%.md$") or rel:match("^labkit/labs/[^/]+%.md$")
      or rel:match("^tracks/[^/]+%.md$") or rel:match("^tutor/[^/]+%.md$")
      or rel:match("^site/[^/]+%.qmd$")
end

local function relative_from_current(rel)
  local up = ""
  if cur_dir ~= "" then
    local _, depth = cur_dir:gsub("/", "")
    up = string.rep("../", depth + 1)
  end
  return up .. rel
end

-- Final URL for a repo-relative path (with optional #anchor).
local function url_for(rel, anchor)
  anchor = anchor or ""
  if rel:find("*", 1, true) then           -- glob such as tracks/track-*.md -> its folder
    local dir = rel:match("^(.*)/[^/]*$") or ""
    return GH_TREE .. dir
  end
  if is_page(rel) and not rel:find("README") then
    local html = rel:gsub("%.q?md$", ".html")
    if is_pdf then return SITE .. html .. anchor end
    return relative_from_current(html) .. anchor
  end
  if rel:match("/$") then return GH_TREE .. rel:gsub("/$", "") end
  if not rel:match("%.%w+$") and not ROOT_FILES[rel] then return GH_TREE .. rel end
  return GH_BLOB .. rel
end

local PATHLIKE = "^[%w%._%-/%*]+$"

function Code(el)
  local t = el.text
  if not t:match(PATHLIKE) or not t:find("[/.]") then return nil end
  if not (t:match("%.%w+$") or t:match("/$")) then return nil end
  local rel = to_repo_path(t)
  if not rel then return nil end
  if not rel:find("*", 1, true) and not exists(rel) and not exists((rel:gsub("/$", ""))) then return nil end
  return pandoc.Link({ el }, url_for(rel))
end

-- The chapter header quote ("Roles and depth / Hours / Labs") is written as three
-- lines of one paragraph; keep them on separate lines.
function BlockQuote(el)
  local first = el.content[1]
  if first and (first.t == "Para" or first.t == "Plain") and pandoc.utils.stringify(first):match("^Roles and depth") then
    el.content[1] = first:walk({ SoftBreak = function() return pandoc.LineBreak() end })
    return pandoc.Div({ el }, pandoc.Attr("", { "chapter-meta" }))
  end
end

-- Website: ```mermaid blocks are drawn in the browser (site/assets/roles.js loads Mermaid).
-- The PDF build turns them into {mermaid} cells instead (meta/scripts/build_pdf.py).
function CodeBlock(el)
  if is_html and el.classes:includes("mermaid") then
    local esc = el.text:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;")
    return pandoc.RawBlock("html", '<pre class="mermaid btp-diagram">' .. esc .. "</pre>")
  end
end

function Link(el)
  local target, anchor = el.target:match("^([^#]*)(#?.*)$")
  local rel = to_repo_path(target)
  if not rel then return nil end
  el.target = url_for(rel, anchor)
  return el
end

-- Chapter openers, Wider view, title block ---------------------------------

local function progress_block(n)
  local pct = math.floor(100 * (n + 1) / (LAST_CHAPTER + 1) + 0.5)
  if is_html then
    return pandoc.RawBlock("html", string.format(
      '<div class="chapter-progress" aria-label="Chapter %d of %d">' ..
      '<div class="bar"><span style="width:%d%%"></span></div>' ..
      '<span class="label">Chapter %d of %d</span></div>' ..
      '<div class="role-banner" data-chapter="%d"></div>', n, LAST_CHAPTER, pct, n, LAST_CHAPTER, n))
  elseif is_pdf then
    return pandoc.RawBlock("typst", string.format("#btp-progress(%d, %d)", n, LAST_CHAPTER))
  end
end

local function header_text(h) return pandoc.utils.stringify(h.content) end

local function script_tag()
  local up = ""
  if cur_dir ~= "" then
    local _, depth = cur_dir:gsub("/", "")
    up = string.rep("../", depth + 1)
  end
  return pandoc.RawBlock("html", '<script src="' .. up .. 'site/assets/roles.js" data-root="' .. up .. '"></script>')
end

function Pandoc(doc)
  local blocks = doc.blocks
  local out = pandoc.List()

  -- Chapter 0 starts with the book's title block: drop everything before "Chapter 0".
  if cur_rel:match("^book/00%-") then
    local start = 1
    for i, b in ipairs(blocks) do
      if b.t == "Header" and b.level == 1 and header_text(b):match("^Chapter 0") then start = i break end
    end
    local kept = pandoc.List()
    for i = start, #blocks do kept:insert(blocks[i]) end
    blocks = kept
  end

  local i = 1
  while i <= #blocks do
    local b = blocks[i]
    if b.t == "Header" and b.level == 1 then
      out:insert(b)
      local n = tonumber(header_text(b):match("^Chapter (%d+)"))
      if n then out:insert(progress_block(n)) end
      i = i + 1
    elseif is_html and b.t == "Header" and b.level == 2 and header_text(b):match("^Wider view") then
      -- collect the section until the next level-1/2 header
      local body = pandoc.List()
      local j = i + 1
      while j <= #blocks and not (blocks[j].t == "Header" and blocks[j].level <= 2) do
        body:insert(blocks[j]); j = j + 1
      end
      out:insert(b)
      local callout = quarto.Callout({ type = "note", collapse = true, content = body,
        title = "Wider view: lighter material, Aware level. Open to read." })
      out:insert(callout)
      i = j
    else
      out:insert(b)
      i = i + 1
    end
  end

  if is_html then
    -- Website: the first level-1 heading becomes the page title (Quarto shows it in the
    -- title block, the browser tab and search), so it is removed from the body.
    if doc.meta.title == nil then
      for k, b in ipairs(out) do
        if b.t == "Header" and b.level == 1 then
          doc.meta.title = pandoc.MetaInlines(b.content)
          doc.meta.pagetitle = pandoc.utils.stringify(b.content)
          out:remove(k)
          break
        end
      end
    end
    out:insert(script_tag())
  end
  doc.blocks = out
  return doc
end

return {
  { Code = Code, Link = Link, BlockQuote = BlockQuote, CodeBlock = CodeBlock },
  { Pandoc = Pandoc },
}
