/* Beyond the Prompt — role-aware website features.
 * Everything runs in the reader's browser. The chosen role, time track and
 * self-assessment marks are kept in localStorage; nothing is sent anywhere.
 * Data comes from site/data/*.json, generated from Appendices A, B and E.
 */
(function () {
  "use strict";
  var script = document.currentScript;
  var ROOT = (script && script.getAttribute("data-root")) || "";
  var KEY_ROLE = "btp-role", KEY_TRACK = "btp-track", KEY_ASSESS = "btp-assessment";
  var ROLE_NAMES = {
    AIE: "AI Engineer",
    SYS: "AI Systems / Transformation Engineer",
    FDE: "Forward Deployed Engineer",
    PO: "AI Product Owner / product leadership"
  };
  var MODE_TEXT = {
    full: "full chapter and lab",
    core: "Core section only, lab optional",
    skim: "skim: read “Why it matters” and the Wider view"
  };
  var LEVELS = { A: "Aware", U: "Use", B: "Build", O: "Operate", L: "Lead" };

  function store(key, val) {
    try { if (val === undefined) return localStorage.getItem(key); localStorage.setItem(key, val); } catch (e) { return null; }
  }
  function getRole() { var r = store(KEY_ROLE); return ROLE_NAMES[r] ? r : null; }
  function getTrack() { return store(KEY_TRACK) || "standard"; }
  function el(tag, attrs, children) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "text") n.textContent = attrs[k]; else if (k === "html") n.innerHTML = attrs[k]; else n.setAttribute(k, attrs[k]);
    });
    (children || []).forEach(function (c) { if (c) n.appendChild(c); });
    return n;
  }
  function md(s) { // tiny inline Markdown: **bold** only, after escaping
    var d = document.createElement("div"); d.textContent = s;
    return d.innerHTML.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  }
  var cache = {};
  function load(name) {
    if (!cache[name]) cache[name] = fetch(ROOT + "site/data/" + name + ".json").then(function (r) { return r.json(); });
    return cache[name];
  }
  function fmtHours(h) { return (Math.round(h * 2) / 2).toString().replace(/\.0$/, ""); }

  /* Navbar chip and repository link ------------------------------------ */
  function updateChip() {
    var link = document.querySelector('.navbar a[href$="#pick-your-role"]');
    var chip = link && (link.querySelector(".menu-text") || link);
    if (chip) chip.textContent = "Role: " + (getRole() || "pick one");
  }
  function setRepoLink() {
    load("site").then(function (s) {
      document.querySelectorAll('.navbar a[href="https://github.com/"]').forEach(function (a) {
        if (s.repo) a.href = "https://github.com/" + s.repo;
      });
    }).catch(function () {});
  }

  /* Chapter banner ------------------------------------------------------- */
  function renderBanners() {
    var banners = document.querySelectorAll(".role-banner");
    if (!banners.length) return;
    load("roles").then(function (data) {
      banners.forEach(function (b) {
        var n = parseInt(b.getAttribute("data-chapter"), 10);
        var ch = data.chapters.filter(function (c) { return c.number === n; })[0];
        var role = getRole();
        b.innerHTML = "";
        if (!ch) return;
        if (!role) {
          b.appendChild(el("p", { html: 'Pick your role on the <a href="' + ROOT + 'site/index.html#pick-your-role">home page</a> to see how deep to go in this chapter.' }));
          return;
        }
        var r = ch.roles[role];
        b.className = "role-banner mode-" + r.mode;
        b.appendChild(el("p", { html: "<strong>For " + role + "</strong> (" + ROLE_NAMES[role] + "): " + MODE_TEXT[r.mode] +
          (r.note ? " — focus on " + md(r.note) : "") + " · about " + fmtHours(ch.hours[role]) + " h. " +
          '<a href="' + ROOT + 'site/index.html#pick-your-role">Change role</a>' }));
      });
    });
  }

  /* Home page: role and track picker --------------------------------------- */
  function renderPicker() {
    var box = document.getElementById("role-picker");
    if (!box) return;
    load("roles").then(function (data) {
      function draw() {
        box.innerHTML = "";
        var role = getRole(), track = getTrack();
        var roleRow = el("div", { class: "picker-row", role: "radiogroup", "aria-label": "Role" });
        data.roles.forEach(function (r) {
          var btn = el("button", { type: "button", class: "btn " + (r === role ? "btn-primary" : "btn-outline-primary"), "aria-pressed": String(r === role) },
            [el("strong", { text: r }), el("span", { text: " " + ROLE_NAMES[r] + " · ~" + data.totals[r] + " h" })]);
          btn.addEventListener("click", function () { store(KEY_ROLE, r); draw(); updateChip(); });
          roleRow.appendChild(btn);
        });
        var trackRow = el("div", { class: "picker-row", role: "radiogroup", "aria-label": "Time track" });
        [["intensive", "6 weeks · 20-22 h/week"], ["standard", "8 weeks · 15 h/week"], ["relaxed", "12 weeks · 10 h/week"]].forEach(function (t) {
          var btn = el("button", { type: "button", class: "btn btn-sm " + (t[0] === track ? "btn-secondary" : "btn-outline-secondary"), "aria-pressed": String(t[0] === track), text: t[1] });
          btn.addEventListener("click", function () { store(KEY_TRACK, t[0]); draw(); });
          trackRow.appendChild(btn);
        });
        box.appendChild(el("p", { class: "picker-label", text: "1. Your target role" }));
        box.appendChild(roleRow);
        box.appendChild(el("p", { class: "picker-label", text: "2. Your time track" }));
        box.appendChild(trackRow);
        if (role) {
          box.appendChild(el("p", { class: "picker-next", html: '3. Open your <a href="' + ROOT + 'site/study-map.html">study map</a> and start with <a href="' + ROOT + 'book/00-How-to-Use.html">Chapter 0</a>.' }));
        }
      }
      draw();
    });
  }

  /* Study map ---------------------------------------------------------------- */
  function renderStudyMap() {
    var box = document.getElementById("study-map");
    if (!box) return;
    var role = getRole(), trackKey = getTrack();
    if (!role) {
      box.innerHTML = '<p>Pick your role on the <a href="' + ROOT + 'site/index.html#pick-your-role">home page</a> first.</p>';
      return;
    }
    load("roles").then(function (data) {
      var byNum = {}; data.chapters.forEach(function (c) { byNum[c.number] = c; });
      var path = data.paths[role], track = data.tracks[trackKey];
      box.innerHTML = "";
      box.appendChild(el("p", { class: "lead", html: "<strong>" + role + "</strong> · " + ROLE_NAMES[role] + " · ~" + data.totals[role] +
        " h · " + md(track.title) + ' · <a href="' + ROOT + 'site/index.html#pick-your-role">change</a>' }));
      box.appendChild(el("p", { html: "<strong>Strength to show in interviews:</strong> " + md(path.strength) }));

      box.appendChild(el("h2", { text: "Your chapters, in order" }));
      var ol = el("ol", { class: "study-path" });
      path.steps.forEach(function (s) {
        var c = byNum[s.chapter]; if (!c) return;
        var r = c.roles[role];
        var mode = s.core_only && r.mode === "full" ? "core" : r.mode;
        var labs = c.labs.map(function (l) { return '<a href="' + ROOT + l.page + '">' + md(l.title) + "</a>"; }).join(", ");
        ol.appendChild(el("li", { class: "mode-" + mode, html:
          '<a href="' + ROOT + c.page + '">Chapter ' + c.number + " · " + md(c.title) + "</a>" +
          ' <span class="badge mode-badge">' + MODE_TEXT[mode].split(",")[0].split(":")[0] + "</span>" +
          " <span class=\"hours\">~" + fmtHours(c.hours[role]) + " h</span>" +
          (r.note ? ' <span class="note">focus: ' + md(r.note) + "</span>" : "") +
          (labs && mode !== "skim" ? '<div class="labs">Lab: ' + labs + "</div>" : "") }));
      });
      box.appendChild(ol);
      var skipped = data.chapters.filter(function (c) { return path.steps.every(function (s) { return s.chapter !== c.number; }); });
      if (skipped.length) {
        box.appendChild(el("p", { class: "text-muted", html: "Not on your path (skim if curious): " + skipped.map(function (c) {
          return '<a href="' + ROOT + c.page + '">' + c.number + " " + md(c.title) + "</a>"; }).join(" · ") }));
      }

      box.appendChild(el("h2", { text: "Week by week" }));
      var table = el("table", { class: "table table-sm week-plan" });
      table.appendChild(el("thead", {}, [el("tr", {}, [el("th", { text: "Week" }), el("th", { text: "Plan for " + role })])]));
      var tb = el("tbody");
      track.weeks.forEach(function (w) {
        tb.appendChild(el("tr", {}, [el("td", { text: String(w.week) }), el("td", { html: md(w.plan[role]) })]));
      });
      table.appendChild(tb); box.appendChild(table);
      box.appendChild(el("p", { class: "text-muted", html: "Bold chapter numbers are full chapters for your role. Source: Appendix A (role guide) and Appendix B (time tracks)." }));
    });
  }

  /* Self-assessment ---------------------------------------------------------- */
  function loadMarks() { try { return JSON.parse(store(KEY_ASSESS) || "{}"); } catch (e) { return {}; } }
  function saveMarks(m) { store(KEY_ASSESS, JSON.stringify(m)); }

  function renderAssessment() {
    var box = document.getElementById("assessment");
    if (!box) return;
    var role = getRole();
    if (!role) {
      box.innerHTML = '<p>Pick your role on the <a href="' + ROOT + 'site/index.html#pick-your-role">home page</a> first.</p>';
      return;
    }
    Promise.all([load("assessment"), load("roles")]).then(function (res) {
      var items = res[0].items.filter(function (i) { return i.roles.indexOf(role) >= 0; });
      var pages = {}; res[1].chapters.forEach(function (c) { pages[c.number] = c.page; });
      var marks = loadMarks();
      box.innerHTML = "";
      var summary = el("div", { class: "assess-summary" });
      box.appendChild(summary);

      function refreshSummary() {
        var can = 0, notyet = 0;
        items.forEach(function (i) { if (marks[i.id] === "can") can++; else if (marks[i.id] === "not") notyet++; });
        var pct = items.length ? Math.round(100 * can / items.length) : 0;
        summary.innerHTML = "<p><strong>" + role + "</strong> · " + items.length + " items · " + can + " can do · " + notyet +
          " not yet · " + (items.length - can - notyet) + ' open · <a href="' + ROOT + 'site/index.html#pick-your-role">change role</a></p>' +
          '<div class="chapter-progress"><div class="bar"><span style="width:' + pct + '%"></span></div><span class="label">' + pct + "% can do</span></div>";
        var gaps = items.filter(function (i) { return marks[i.id] === "not"; });
        if (gaps.length) {
          var ul = el("ul", { class: "gap-list" });
          gaps.forEach(function (g) {
            var where = /^Lab (\d+)/.test(g.proof) ? g.proof : "Chapter " + g.chapter;
            ul.appendChild(el("li", { html: g.id + " — " + md(g.question) + ' → <a href="' + ROOT + pages[g.chapter] + '">' + where + "</a>" }));
          });
          summary.appendChild(el("details", { class: "gaps" }, [el("summary", { text: "Your gap list (" + gaps.length + ")" }), ul]));
        }
      }

      var chapters = [];
      items.forEach(function (i) { if (chapters.indexOf(i.chapter) < 0) chapters.push(i.chapter); });
      chapters.forEach(function (n) {
        var chItems = items.filter(function (i) { return i.chapter === n; });
        box.appendChild(el("h2", { html: '<a href="' + ROOT + pages[n] + '">Chapter ' + n + " — " + md(chItems[0].chapter_title) + "</a>" }));
        chItems.forEach(function (i) {
          var card = el("div", { class: "assess-item", id: i.id });
          card.appendChild(el("p", { class: "q", html: '<span class="badge level">' + i.level + " · " + LEVELS[i.level] + "</span> <strong>" + i.id + "</strong> " + md(i.question) }));
          var pts = el("ul"); i.points.forEach(function (p) { pts.appendChild(el("li", { html: md(p) })); });
          card.appendChild(el("details", {}, [el("summary", { text: "Show what a good answer contains" }), pts,
            el("p", { class: "proof", text: "Proof: " + i.proof })]));
          var row = el("div", { class: "marks" });
          [["can", "Can do", "btn-success"], ["not", "Not yet", "btn-warning"], ["", "Clear", "btn-link"]].forEach(function (m) {
            var b = el("button", { type: "button", class: "btn btn-sm " + (marks[i.id] === m[0] && m[0] ? m[2] : (m[0] ? "btn-outline-secondary" : "btn-link")), text: m[1] });
            b.addEventListener("click", function () {
              if (m[0]) marks[i.id] = m[0]; else delete marks[i.id];
              saveMarks(marks);
              row.querySelectorAll("button").forEach(function (x, k) {
                var mm = [["can", "btn-success"], ["not", "btn-warning"]][k];
                if (mm) x.className = "btn btn-sm " + (marks[i.id] === mm[0] ? mm[1] : "btn-outline-secondary");
              });
              refreshSummary();
            });
            row.appendChild(b);
          });
          card.appendChild(row);
          box.appendChild(card);
        });
      });
      refreshSummary();
    });
  }

  /* Diagrams: Mermaid from a CDN, only on pages that have diagrams ------------- */
  function renderDiagrams() {
    if (!document.querySelector("pre.btp-diagram")) return;
    var dark = document.body.classList.contains("quarto-dark");
    import("https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs").then(function (m) {
      m.default.initialize({ startOnLoad: false, theme: dark ? "dark" : "neutral", securityLevel: "strict" });
      m.default.run({ querySelector: "pre.btp-diagram" });
    }).catch(function () { /* offline: the diagram source stays visible as text */ });
  }

  function init() {
    renderDiagrams();
    updateChip(); setRepoLink(); renderBanners(); renderPicker(); renderStudyMap(); renderAssessment();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
