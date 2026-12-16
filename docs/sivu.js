// Suomeksi sanottuna: kunnan muistaminen, aihesuodatus, jakaminen ja termiselitykset.
(function () {
  var AVAIN = "ss-kunta";

  function lue() { try { return JSON.parse(localStorage.getItem(AVAIN)); } catch (e) { return null; } }
  function tallenna(v) { try { localStorage.setItem(AVAIN, JSON.stringify(v)); } catch (e) {} }
  function unohda() { try { localStorage.removeItem(AVAIN); } catch (e) {} }

  // Kunta- ja juttusivu tallentavat kunnan muistiin.
  var merkki = document.querySelector("[data-tallenna-kunta]");
  if (merkki) tallenna({ slug: merkki.dataset.tallennaKunta, nimi: merkki.dataset.kuntaNimi });

  // Kuntavalinta: sulkeutuu, kun napautetaan muualle tai painetaan Esc.
  var kv = document.querySelector(".kuntavalinta");
  if (kv) {
    document.addEventListener("click", function (e) { if (kv.open && !kv.contains(e.target)) kv.open = false; });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && kv.open) { kv.open = false; kv.querySelector("summary").focus(); } });
  }

  var valittuKunta = "";
  var valittuAihe = "";

  function paivita() {
    var rivit = document.querySelectorAll(".lista .rivi");
    var juttuja = 0;
    var nakyvia = 0;
    rivit.forEach(function (r) {
      var ok = (!valittuKunta || r.dataset.kunta === valittuKunta) &&
               (!valittuAihe || (" " + r.dataset.aiheet + " ").indexOf(" " + valittuAihe + " ") >= 0);
      r.hidden = !ok;
      if (ok) juttuja++;
      if (ok) nakyvia++;
    });
    var tyhja = document.querySelector(".tyhja");
    if (tyhja) {
      tyhja.hidden = juttuja > 0;
      tyhja.textContent = valittuAihe ? "Tästä aiheesta ei ole vielä juttuja." : "Juttuja ei ole vielä.";
    }
  }

  // "Kaikki kunnat" unohtaa muistetun kunnan.
  if (/[?&]kaikki\b/.test(location.search)) unohda();

  // Etusivulla näytetään muistetun kunnan uutiset ensin.
  var oma = document.querySelector(".oma-kunta");
  var muisti = lue();
  if (oma && muisti && document.querySelector('.kuntanappi[data-kunta="' + muisti.slug + '"]')) {
    valittuKunta = muisti.slug;
    oma.querySelector("strong").textContent = muisti.nimi;
    oma.hidden = false;
    document.querySelectorAll(".kuntanappi.valittu").forEach(function (n) { n.classList.remove("valittu"); });
    document.querySelector('.kuntanappi[data-kunta="' + muisti.slug + '"]').classList.add("valittu");
    if (kv) kv.querySelector(".kv-nimi").textContent = muisti.nimi;
    oma.querySelector("[data-unohda]").addEventListener("click", function () {
      unohda();
      valittuKunta = "";
      oma.hidden = true;
      document.querySelectorAll(".kuntanappi").forEach(function (n) { n.classList.toggle("valittu", n.dataset.kunta === ""); });
      if (kv) kv.querySelector(".kv-nimi").textContent = "Kaikki kunnat";
      paivita();
    });
  }

  document.querySelectorAll(".aiheet .aihe").forEach(function (nappi) {
    nappi.addEventListener("click", function () {
      valittuAihe = nappi.dataset.aihe;
      document.querySelectorAll(".aiheet .aihe").forEach(function (n) { n.classList.toggle("valittu", n === nappi); });
      paivita();
    });
  });

  // Tulossa-osion tila päivämäärän mukaan. Yli 3 viikkoa vanhat piilotetaan.
  var tanaan = new Date(); tanaan.setHours(0, 0, 0, 0);
  document.querySelectorAll(".tulossa-rivi").forEach(function (r) {
    var p = r.dataset.pvm.split("-"), d = new Date(+p[0], +p[1] - 1, +p[2]);
    var pv = Math.round((d - tanaan) / 86400000), tila = r.querySelector(".tila");
    var teksti = d.getDate() + "." + (d.getMonth() + 1) + ".";
    if (pv > 0) tila.textContent = "Kokous " + teksti;
    else if (pv === 0) tila.textContent = "Kokous tänään";
    else tila.textContent = "Käsitelty " + teksti + " – pöytäkirjaa odotetaan";
    if (pv < -21) r.remove();
  });
  var tl = document.querySelector(".tulossa-lista");
  if (tl && !tl.querySelector(".rivi")) document.querySelector(".tyhja-tulossa").hidden = false;

  paivita();

  // Palautelomake: lähetys /api/palaute-osoitteeseen.
  var alku = Date.now();
  document.querySelectorAll(".palautelomake").forEach(function (f) {
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var tila = f.querySelector(".palaute-tila"), nappi = f.querySelector("button");
      nappi.disabled = true; tila.textContent = "Lähetetään…";
      fetch("/api/palaute", {
        method: "POST", headers: { "content-type": "application/json" },
        body: JSON.stringify({
          tyyppi: f.tyyppi.value, viesti: f.viesti.value, yhteys: f.yhteys.value,
          kotisivu: f.kotisivu.value, sivu: f.dataset.sivu, otsikko: f.dataset.otsikko,
          aika: Date.now() - alku
        })
      }).then(function (r) { return r.json(); }).then(function (d) {
        if (d.ok) { f.reset(); tila.textContent = "Kiitos! Palaute on vastaanotettu."; }
        else { tila.textContent = d.virhe || "Lähetys epäonnistui."; }
      }).catch(function () { tila.textContent = "Lähetys epäonnistui. Yritä myöhemmin uudelleen."; })
        .then(function () { nappi.disabled = false; });
    });
  });

  // Jaa-nappi: puhelimen oma jakovalikko, muuten linkki leikepöydälle.
  document.querySelectorAll("[data-jaa]").forEach(function (nappi) {
    nappi.addEventListener("click", function () {
      var url = nappi.dataset.url, otsikko = nappi.dataset.otsikko;
      if (navigator.share) {
        navigator.share({ title: otsikko, url: url }).catch(function () {});
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(url).then(function () {
          nappi.textContent = "Linkki kopioitu";
          setTimeout(function () { nappi.textContent = "Jaa"; }, 2000);
        });
      }
    });
  });
  // Termiselitykset: napautus avaa selityksen kappaleen alle, toinen napautus sulkee.
  var sanastoEl = document.getElementById("sanasto");
  var sanasto = {};
  try { if (sanastoEl) sanasto = JSON.parse(sanastoEl.textContent); } catch (e) {}
  document.querySelectorAll("a.termi").forEach(function (a) {
    var t = sanasto[a.dataset.termi];
    if (!t) return;
    var laatikko = null;
    a.setAttribute("role", "button");
    a.addEventListener("click", function (e) {
      e.preventDefault();
      if (laatikko) {
        laatikko.remove(); laatikko = null;
        a.setAttribute("aria-expanded", "false");
        return;
      }
      laatikko = document.createElement("div");
      laatikko.className = "termi-selitys";
      laatikko.setAttribute("role", "note");
      var s = document.createElement("strong"); s.textContent = t.termi + ": ";
      var lisaa = document.createElement("a"); lisaa.href = a.getAttribute("href"); lisaa.textContent = "Kaikki termit";
      laatikko.appendChild(s);
      laatikko.appendChild(document.createTextNode(t.selitys + " "));
      (t.lahteet || []).forEach(function (l) {
        var la = document.createElement("a"); la.href = l.url; la.textContent = "Lähde: " + l.nimi;
        laatikko.appendChild(la); laatikko.appendChild(document.createTextNode(" · "));
      });
      laatikko.appendChild(lisaa);
      var lohko = a.closest("p, li, dd") || a.parentNode;
      lohko.insertAdjacentElement("afterend", laatikko);
      a.setAttribute("aria-expanded", "true");
    });
  });
})();
