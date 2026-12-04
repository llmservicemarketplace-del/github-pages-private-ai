/* NFCcop shop links: turns product words in guide text into store links.
   - First match of each product per page only; capped by max_links_per_page.
   - Skips headings, existing links, buttons, nav, header, footer, code, and anything inside [data-no-shop].
   - Links carry rel="sponsored nofollow noopener" (Google's rule for affiliate links).
   - Appends the commission disclosure once if any link was added.
   Usage: <script src="/assets/js/shoplinks.js" defer></script>  (optionally on <main data-shop-scope>) */
(function () {
  var SKIP = /^(A|H1|H2|H3|H4|H5|H6|BUTTON|NAV|HEADER|FOOTER|CODE|PRE|SCRIPT|STYLE|TEXTAREA|SELECT|LABEL)$/;
  var NEG = /\b(not|don't|do not|never|avoid|instead of|no)\b/i;
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }
  function url(tag, q) { return "https://www.amazon.com/s?k=" + encodeURIComponent(q) + "&tag=" + encodeURIComponent(tag); }
  function skipped(node, root) {
    for (var n = node.parentNode; n && n !== root.parentNode; n = n.parentNode) {
      if (n.nodeType === 1 && (SKIP.test(n.tagName) || n.hasAttribute("data-no-shop"))) return true;
    }
    return false;
  }
  function run(cfg) {
    var root = document.querySelector("[data-shop-scope]") || document.querySelector("article") || document.querySelector("main");
    if (!root || root.hasAttribute("data-no-shop")) return;
    var terms = [];
    cfg.kits.forEach(function (k) { k.items.forEach(function (it) {
      if (it.pattern) terms.push({ src: it.pattern, len: it.pattern.length, item: it });
      (it.keywords || []).forEach(function (w) { terms.push({ src: esc(w), len: w.length, item: it }); });
    }); });
    terms.sort(function (a, b) { return b.len - a.len; }); // longer/more specific phrases first ("roof tarp" before "tarp")
    var used = {}, count = 0, max = cfg.max_links_per_page || 8;
    terms.forEach(function (t) {
      if (count >= max || used[t.item.id]) return;
      var re = new RegExp("\\b(?:" + t.src + ")\\b", "i");
      var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
      var node;
      while ((node = walker.nextNode())) {
        var m = re.exec(node.nodeValue);
        if (!m || skipped(node, root)) continue;
        // never sell what the sentence warns against ("do not use bungee cords", "avoid", "never")
        var before = node.nodeValue.slice(0, m.index).split(/[.!?]/).pop();
        if (NEG.test(before)) continue;
        // per-product context guard: skip if the sentence is about a hazard or disposal of this item
        if (t.item.skip_if) {
          var rest = node.nodeValue.slice(m.index).split(/[.!?]/)[0];
          if (new RegExp(t.item.skip_if, "i").test(before + rest)) continue;
        }
        var after = node.splitText(m.index);
        after.nodeValue = after.nodeValue.slice(m[0].length);
        var a = document.createElement("a");
        a.href = url(cfg.affiliate_tag, t.item.search);
        a.rel = "sponsored nofollow noopener";
        a.target = "_blank";
        a.className = "shop-link";
        a.title = "Shop: " + t.item.name + " (supports NFCcop)";
        a.textContent = m[0];
        a.dataset.shopItem = t.item.id;
        node.parentNode.insertBefore(a, after);
        used[t.item.id] = true; count++;
        break;
      }
    });
    if (count > 0 && !document.getElementById("shop-disclosure")) {
      var p = document.createElement("p");
      p.id = "shop-disclosure";
      p.className = "shop-disclosure";
      p.textContent = cfg.disclosure + " ";
      var s = document.createElement("a"); s.href = "/store/"; s.textContent = "See the full supply lists.";
      p.appendChild(s);
      root.appendChild(p);
    }
  }
  // Shop clicks are a commercial signal: GA4 event only. In Google Ads, import it as a
  // SECONDARY action, category "Other" (Ad Grants policy), never a primary conversion.
  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest("a[href*='amazon.com/']") : null;
    if (!a || typeof window.gtag !== "function") return;
    try {
      window.gtag("event", "shop_link_click", {
        item_id: a.dataset.shopItem || "",
        link_text: (a.textContent || "").trim().slice(0, 80),
        page_path: location.pathname,
        placement: a.classList.contains("shop-link") ? "in_guide" : "store_page",
        transport_type: "beacon"
      });
    } catch (_) {}
  }, true);
  var css = document.createElement("style");
  css.textContent = ".shop-link{text-decoration:underline dotted;text-underline-offset:3px}.shop-link::after{content:' \\1F6D2';font-size:.8em}.shop-disclosure{font-size:.85em;opacity:.8;border-top:1px solid #ccc;padding-top:.6em;margin-top:2em}";
  document.head.appendChild(css);
  fetch("/store/products.json?h=" + Math.floor(Date.now() / 3600000)).then(function (r) { return r.json(); }).then(run).catch(function () {});
})();
