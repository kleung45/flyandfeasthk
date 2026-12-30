/* X70 菲林實驗室互動：揀配方、複製設定。純原生 JS，冇外部依賴。 */
(function () {
  var dataEl = document.getElementById("x70-data");
  if (!dataEl) return;
  var films;
  try { films = JSON.parse(dataEl.textContent || "[]"); } catch (e) { return; }
  if (!films.length) return;

  var detail = document.getElementById("x70-detail");
  var rowsEl = document.getElementById("x70-rows");
  var weakEl = document.getElementById("x70-weak");
  var copyBtn = document.getElementById("x70-copy");
  var esc = function (s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  };
  var menuRows = function (f) {
    var rows = [
      ["菲林模擬 <small>FILM SIMULATION</small>", f.sim, true],
      ["動態範圍 <small>DYNAMIC RANGE</small>", "DR100", false],
      ["高光色調 <small>HIGHLIGHT TONE</small>", f.hl, false],
      ["陰影色調 <small>SHADOW TONE</small>", f.sh, false],
      ["色彩 <small>COLOR</small>", f.col, false],
      ["白平衡 <small>WHITE BALANCE</small>", f.wb, false],
      ["白平衡偏移 <small>WB SHIFT · R, B</small>", f.rb, false]
    ];
    return rows.map(function (r) {
      return '<div class="x70-row' + (r[2] ? " is-sim" : "") + '"><span class="k">' + r[0] +
        '</span><span class="v">' + esc(r[1]) + "</span></div>";
    }).join("");
  };

  function pick(name) {
    var f = films.filter(function (x) { return x.name === name; })[0];
    if (!f || !detail) return;
    document.querySelectorAll(".x70-film-btn, .x70-chip").forEach(function (b) {
      b.classList.toggle("on", b.getAttribute("data-pick") === name);
    });
    var img = detail.querySelector("img");
    if (img) { img.src = f.img; img.alt = f.name + " 24 格色卡對照"; }
    var cap = detail.querySelector(".x70-cap");
    if (cap) cap.textContent = "24 格色卡對照：開源目標 × X70 配方渲染";
    var de = detail.querySelector(".x70-de");
    if (de) de.innerHTML = "ΔE00 <b>" + f.de.toFixed(1) + "</b> · " + (f.de < 7 ? "A" : "B") + " 級";
    var src = detail.querySelector(".x70-src");
    if (src) src.textContent = f.src;
    if (rowsEl) rowsEl.innerHTML = menuRows(f);
    if (weakEl) weakEl.innerHTML = "最弱三格：<b>" + esc(f.weak) + "</b>" +
      (f.bw ? " · 黑白為純 L* 亮度映射" : "");
    if (copyBtn) {
      copyBtn.setAttribute("data-name", f.name);
      copyBtn.textContent = "複製配方";
      copyBtn.classList.remove("done");
    }
  }

  document.addEventListener("click", function (e) {
    var pickEl = e.target.closest("[data-pick]");
    if (pickEl) { pick(pickEl.getAttribute("data-pick")); return; }
    if (e.target && e.target.id === "x70-copy") {
      var f = films.filter(function (x) { return x.name === e.target.getAttribute("data-name"); })[0];
      if (!f) return;
      var txt = "Fujifilm X70 配方 · " + f.name +
        "\n菲林模擬 Film Simulation: " + f.sim +
        "\n動態範圍 Dynamic Range: DR100" +
        "\n高光色調 Highlight Tone: " + f.hl + "   陰影色調 Shadow Tone: " + f.sh + "   色彩 Color: " + f.col +
        "\n白平衡 White Balance: " + f.wb + "   白平衡偏移 WB Shift: " + f.rb;
      var done = function () {
        e.target.textContent = "已複製 ✓";
        e.target.classList.add("done");
        setTimeout(function () { e.target.textContent = "複製配方"; e.target.classList.remove("done"); }, 1800);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(done).catch(fallback);
      } else fallback();
      function fallback() {
        var t = document.createElement("textarea");
        t.value = txt; document.body.appendChild(t); t.select();
        try { document.execCommand("copy"); done(); } catch (err) {}
        document.body.removeChild(t);
      }
    }
  });

  pick(films[0].name);
})();
