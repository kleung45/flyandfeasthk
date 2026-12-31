/* 廣告與分析 Cookie 同意橫幅（地區感知版）
 *
 * 設計取向：
 * 1. 預設「非個人化廣告」（NPA=1），由 <head> 的 inline script 在任何廣告請求之前設定。
 * 2. 透過同源 Cloudflare /cdn-cgi/trace 判斷訪客所在地區（loc）。
 * 3. 若位於 EEA／英國／瑞士：鎖定非個人化廣告、ad_* 同意訊號一律 denied，
 *    不提供「接受個人化廣告」選項（Google 要求該等地區使用認證 CMP；
 *    在啟用 Privacy and messaging 之前，以不個人化作風險緩解）。
 * 4. 其他地區：維持原橫幅，用戶按「接受」才轉為個人化廣告；選擇存 localStorage 180 日。
 * 5. 廣告 script 一律照樣靜態載入——AdSense 需要見到 script 才可驗證網站。
 *
 * 注意：這不是 Google 認證的 CMP。若日後有 EEA／英國／瑞士流量，
 * 仍應在 AdSense 後台啟用「隱私權與訊息（Privacy and messaging）」。
 */
(function () {
  "use strict";

  var KEY = "ff_consent_v1";
  var GEO_KEY = "ff_geo_v1";
  var DAYS = 180;

  var RESTRICTED = {
    AT: 1, BE: 1, BG: 1, HR: 1, CY: 1, CZ: 1, DK: 1, EE: 1, FI: 1, FR: 1,
    DE: 1, GR: 1, HU: 1, IE: 1, IT: 1, LV: 1, LT: 1, LU: 1, MT: 1, NL: 1,
    PL: 1, PT: 1, RO: 1, SK: 1, SI: 1, ES: 1, SE: 1,
    IS: 1, LI: 1, NO: 1, GB: 1, CH: 1
  };

  var geoRestricted = true; // 預設保守：地區未確認前一律視為受限制
  var resolved = false;

  function read() {
    try {
      var raw = localStorage.getItem(KEY);
      if (!raw) return null;
      var obj = JSON.parse(raw);
      if (!obj || !obj.choice || !obj.ts) return null;
      if ((Date.now() - obj.ts) / 86400000 > DAYS) return null;
      return obj;
    } catch (e) {
      return null;
    }
  }

  function save(choice) {
    if (geoRestricted) choice = "denied";
    try {
      localStorage.setItem(KEY, JSON.stringify({ choice: choice, ts: Date.now() }));
    } catch (e) {
      /* 私密模式或封鎖儲存：本次有效即可 */
    }
    apply(choice);
  }

  function apply(choice) {
    var effective = geoRestricted ? "denied" : choice;
    var ads = (window.adsbygoogle = window.adsbygoogle || []);
    ads.requestNonPersonalizedAds = effective === "granted" ? 0 : 1;
    if (typeof window.gtag === "function") {
      window.gtag("consent", "update", {
        ad_storage: effective === "granted" ? "granted" : "denied",
        ad_user_data: effective === "granted" ? "granted" : "denied",
        ad_personalization: effective === "granted" ? "granted" : "denied"
      });
    }
  }

  function el(tag, attrs, text) {
    var n = document.createElement(tag);
    if (attrs) {
      for (var k in attrs) {
        if (Object.prototype.hasOwnProperty.call(attrs, k)) n.setAttribute(k, attrs[k]);
      }
    }
    if (text) n.appendChild(document.createTextNode(text));
    return n;
  }

  function button(label, style, onClick) {
    var b = el("button", { type: "button", style: style }, label);
    b.addEventListener("click", onClick);
    return b;
  }

  function build() {
    if (document.getElementById("ff-consent")) return;

    var wrap = el("div", {
      id: "ff-consent",
      role: "dialog",
      "aria-modal": "false",
      "aria-label": "廣告與分析 Cookie 選擇",
      style: [
        "position:fixed",
        "left:16px",
        "right:16px",
        "bottom:16px",
        "z-index:2147483000",
        "max-width:760px",
        "margin:0 auto",
        "background:#1b1d21",
        "color:#f4f4f5",
        "border:1px solid rgba(255,255,255,.14)",
        "border-radius:14px",
        "box-shadow:0 18px 48px rgba(0,0,0,.42)",
        "padding:16px 18px",
        "font-size:14px",
        "line-height:1.6",
        "font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans TC',sans-serif"
      ].join(";")
    });

    var title = el("strong", { style: "display:block;font-size:15px;margin-bottom:6px" }, "廣告與 Cookie 選擇");
    var p = el(
      "p",
      { style: "margin:0 0 12px;color:#c9ccd1" },
      geoRestricted
        ? "你所在地區（歐洲經濟區／英國／瑞士）只會顯示非個人化廣告，亦不會傳送廣告個人化訊號。詳情見隱私政策。"
        : "本站用 Cookie 顯示廣告（Google AdSense）及統計用量。你可以選擇接受個人化廣告，或只容許必要的非個人化廣告。"
    );
    var link = el("a", { href: "/privacy/", style: "color:#9ecbff;text-decoration:underline" }, "隱私政策");

    var primaryStyle = [
      "appearance:none", "border:0", "border-radius:9px", "padding:9px 16px",
      "font-size:14px", "font-weight:600", "cursor:pointer", "background:#E5484D", "color:#fff"
    ].join(";");
    var secondaryStyle = [
      "appearance:none", "border:1px solid rgba(255,255,255,.28)", "border-radius:9px",
      "padding:9px 16px", "font-size:14px", "cursor:pointer", "background:transparent", "color:#f4f4f5"
    ].join(";");

    var row = el("div", { style: "display:flex;flex-wrap:wrap;gap:8px;align-items:center" });
    if (geoRestricted) {
      row.appendChild(button("繼續瀏覽", primaryStyle, function () {
        save("denied");
        close();
      }));
    } else {
      row.appendChild(button("接受個人化廣告", primaryStyle, function () {
        save("granted");
        close();
      }));
      row.appendChild(button("只接受必要", secondaryStyle, function () {
        save("denied");
        close();
      }));
    }

    wrap.appendChild(title);
    wrap.appendChild(p);
    wrap.appendChild(row);
    var foot = el("p", { style: "margin:10px 0 0;font-size:12px;color:#9aa0a6" });
    foot.appendChild(link);
    wrap.appendChild(foot);
    document.body.appendChild(wrap);
  }

  function close() {
    var n = document.getElementById("ff-consent");
    if (n && n.parentNode) n.parentNode.removeChild(n);
  }

  function afterGeo() {
    resolved = true;
    var saved = read();
    if (!geoRestricted && saved) {
      apply(saved.choice);
    } else {
      apply("denied");
      build();
    }
  }

  function detectRegion() {
    try {
      var cached = sessionStorage.getItem(GEO_KEY);
      if (cached === "restricted" || cached === "other") {
        geoRestricted = cached === "restricted";
        afterGeo();
        return;
      }
    } catch (e) { /* 忽略儲存限制 */ }

    var done = false;
    var timer = setTimeout(function () { finish(""); }, 2000);
    function finish(loc) {
      if (done) return;
      done = true;
      clearTimeout(timer);
      var code = String(loc || "").toUpperCase();
      // 查不到 loc 一律視為受限制，安全優先
      geoRestricted = !(code && !RESTRICTED[code]);
      try { sessionStorage.setItem(GEO_KEY, geoRestricted ? "restricted" : "other"); } catch (e) {}
      afterGeo();
    }

    try {
      fetch("/cdn-cgi/trace", { cache: "no-store" })
        .then(function (r) { return r.ok ? r.text() : ""; })
        .then(function (txt) {
          var m = /(?:^|\n)loc=([A-Za-z]{2})/.exec(txt);
          finish(m ? m[1] : "");
        })
        .catch(function () { finish(""); });
    } catch (e) {
      finish("");
    }
  }

  function init() {
    apply("denied");
    detectRegion();
    window.ffConsent = {
      open: function () { build(); },
      choice: function () {
        var s = read();
        return geoRestricted ? "denied" : (s ? s.choice : null);
      },
      isRegionRestricted: function () { return resolved ? geoRestricted : null; }
    };
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
