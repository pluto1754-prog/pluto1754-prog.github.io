/* AMS팩토리 시공 후기 — posts.json 기반 렌더링 */
(function () {
  "use strict";

  var cardsEl = document.getElementById("cards");
  var emptyEl = document.getElementById("cardsEmpty");
  var filtersEl = document.getElementById("filters");
  var modal = document.getElementById("modal");
  var modalBody = document.getElementById("modalBody");

  var posts = [];
  var current = "all";
  var lastFocus = null;

  var PHONE = "010-9755-7178";
  var KAKAO = "http://pf.kakao.com/_McjvX";

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  function groupOf(brand) {
    var b = String(brand || "");
    if (b.indexOf("BMW") === 0 || b === "미니" || b === "MINI") return "BMW";
    if (b.indexOf("벤츠") === 0 || b.indexOf("메르세데스") === 0) return "벤츠";
    if (b.indexOf("포르쉐") === 0) return "포르쉐";
    if (b.indexOf("아우디") === 0) return "아우디";
    return "기타";
  }

  function dateLabel(d) {
    if (!d) return "";
    var p = String(d).split("-");
    if (p.length !== 3) return d;
    return p[0].slice(2) + "." + p[1] + "." + p[2];
  }

  function thumbHTML(p) {
    if (p.photos && p.photos.length) {
      var first = p.photos[0];
      return '<div class="card-thumb"><img src="' + esc(first.src) + '" alt="' +
        esc(first.alt || p.title) + '" loading="lazy" width="720" height="480"></div>';
    }
    return '<div class="card-thumb placeholder"><span>' + esc(p.brand || "AMS") + "</span></div>";
  }

  function cardHTML(p) {
    var works = (p.works || []).slice(0, 3).map(function (w) {
      return '<span class="work-tag">' + esc(w) + "</span>";
    }).join("");
    return '<button class="card" type="button" data-id="' + esc(p.id) + '" aria-label="' +
      esc(p.title) + ' 후기 열기">' +
      thumbHTML(p) +
      '<div class="card-body">' +
        '<div class="card-meta"><span class="badge">' + esc(p.brand) + "</span>" +
          "<span>" + esc(p.model) + "</span><span>·</span><span>" + esc(dateLabel(p.date)) + "</span></div>" +
        "<h3>" + esc(p.title) + "</h3>" +
        '<p class="excerpt">' + esc(p.summary) + "</p>" +
        '<div class="card-works">' + works + "</div>" +
      "</div></button>";
  }

  function render() {
    var list = posts.filter(function (p) {
      return current === "all" || groupOf(p.brand) === current;
    });
    if (!list.length) {
      cardsEl.innerHTML = "";
      emptyEl.hidden = false;
      return;
    }
    emptyEl.hidden = true;
    cardsEl.innerHTML = list.map(cardHTML).join("");
  }

  function openPost(id) {
    var p = null;
    for (var i = 0; i < posts.length; i++) if (posts[i].id === id) { p = posts[i]; break; }
    if (!p) return;

    var works = (p.works || []).map(function (w) {
      return "<li>" + esc(w) + "</li>";
    }).join("");
    var paras = String(p.body || "").split(/\n{2,}/).filter(Boolean).map(function (t) {
      return "<p>" + esc(t).replace(/\n/g, "<br>") + "</p>";
    }).join("");
    var extra = (p.photos || []).slice(1).map(function (ph) {
      return '<img src="' + esc(ph.src) + '" alt="' + esc(ph.alt || p.title) + '" loading="lazy">';
    }).join("");

    modalBody.innerHTML =
      ((p.photos && p.photos.length)
        ? '<img class="modal-photo" src="' + esc(p.photos[0].src) + '" alt="' + esc(p.photos[0].alt || p.title) + '">'
        : "") +
      '<div class="modal-body">' +
        '<div class="modal-meta"><span class="badge">' + esc(p.brand) + "</span>" +
          "<span>" + esc(p.model) + "</span><span>·</span><span>" + esc(dateLabel(p.date)) + "</span></div>" +
        "<h2>" + esc(p.title) + "</h2>" +
        (works ? '<div class="modal-section"><h3>시공 내역</h3><ul class="works-list">' + works + "</ul></div>" : "") +
        (paras ? '<div class="modal-section modal-text">' + paras + "</div>" : "") +
        (extra ? '<div class="modal-photos">' + extra + "</div>" : "") +
        '<div class="modal-cta">' +
          '<a class="btn btn-primary" href="tel:' + PHONE.replace(/-/g, "") + '">전화 상담</a>' +
          '<a class="btn btn-line" href="' + KAKAO + '" target="_blank" rel="noopener">카톡 상담</a>' +
        "</div>" +
      "</div>";

    lastFocus = document.activeElement;
    modal.hidden = false;
    document.body.style.overflow = "hidden";
    modal.querySelector(".modal-close").focus();
  }

  function closeModal() {
    modal.hidden = true;
    document.body.style.overflow = "";
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  cardsEl.addEventListener("click", function (e) {
    var card = e.target.closest(".card");
    if (card) openPost(card.getAttribute("data-id"));
  });

  filtersEl.addEventListener("click", function (e) {
    var chip = e.target.closest(".chip");
    if (!chip) return;
    current = chip.getAttribute("data-brand");
    Array.prototype.forEach.call(filtersEl.querySelectorAll(".chip"), function (c) {
      var on = c === chip;
      c.classList.toggle("is-active", on);
      c.setAttribute("aria-selected", on ? "true" : "false");
    });
    render();
  });

  modal.addEventListener("click", function (e) {
    if (e.target.hasAttribute("data-close")) closeModal();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !modal.hidden) closeModal();
  });

  var y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();

  fetch("posts.json", { cache: "no-cache" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (data) {
      posts = (data.posts || []).slice().sort(function (a, b) {
        return String(b.date || "").localeCompare(String(a.date || ""));
      });
      render();
    })
    .catch(function () {
      if (cardsEl.querySelector(".card")) {
        emptyEl.hidden = false;
        emptyEl.textContent = "최신 시공 후기를 불러오지 못해 대표 시공만 표시하고 있습니다. 카톡으로 최근 작업을 문의해 주세요.";
        return;
      }
      cardsEl.innerHTML = "";
      emptyEl.hidden = false;
      emptyEl.textContent = "시공 후기를 불러오지 못했습니다. 카톡으로 최근 작업을 문의해 주세요.";
    });
})();
