// Checkpoints interactivos con progreso guardado en el navegador.
// Funciona sobre los bloques <details class="checkpoint"> que genera el curso.
(function () {
  "use strict";
  var CLAVE = "reverse-engineering-course:progreso";
  var pagina = location.pathname.replace(/\/+$/, "") || "/";

  function cargar() {
    try { return JSON.parse(localStorage.getItem(CLAVE) || "{}"); }
    catch (e) { return {}; }
  }
  function guardar(todo) {
    try { localStorage.setItem(CLAVE, JSON.stringify(todo)); } catch (e) {}
  }
  var progreso = cargar();
  if (!progreso[pagina]) progreso[pagina] = {};

  function idDe(det, i) {
    var s = det.querySelector("summary");
    return i + "-" + (s ? s.textContent.trim().slice(0, 40) : "");
  }

  function pintarBadge() {
    var total = document.querySelectorAll("details.checkpoint").length;
    if (!total) return;
    var hechos = 0;
    Object.keys(progreso[pagina] || {}).forEach(function (k) {
      if (progreso[pagina][k]) hechos++;
    });
    var badge = document.querySelector(".quiz-progreso");
    if (!badge) {
      badge = document.createElement("a");
      badge.className = "quiz-progreso";
      var raiz = location.origin + "/" + location.pathname.split("/")[1] + "/";
      badge.href = raiz + "assets/interactivo/reto.html";
      badge.title = "Abrir el cuestionario con corrección automática y progreso";
      badge.style.color = "#fff";
      badge.style.textDecoration = "none";
      document.body.appendChild(badge);
    }
    badge.textContent = "Checkpoints: " + hechos + "/" + total + "\nCuestionario \u2197";
  }

  function montar(det, i) {
    var id = idDe(det, i);
    var bar = document.createElement("div");
    bar.className = "quiz-bar";

    var ver = document.createElement("button");
    ver.textContent = "Comprobar";
    bar.appendChild(ver);

    var ok = document.createElement("button");
    ok.textContent = "Lo tenía bien";
    ok.className = "ok";
    var no = document.createElement("button");
    no.textContent = "No lo tenía";
    no.className = "no";
    bar.appendChild(ok);
    bar.appendChild(no);

    var estado = document.createElement("span");
    estado.className = "quiz-estado";
    bar.appendChild(estado);

    det.appendChild(bar);

    function refrescar() {
      var v = progreso[pagina][id];
      ok.classList.toggle("activo", v === "ok");
      no.classList.toggle("activo", v === "no");
      estado.textContent = v === "ok" ? "dominado" : v === "no" ? "a repasar" : "";
      pintarBadge();
    }
    refrescar();

    ver.addEventListener("click", function () {
      det.open = true;
      ver.hidden = true;
    });
    function marca(v) {
      progreso[pagina][id] = progreso[pagina][id] === v ? null : v;
      if (!progreso[pagina][id]) delete progreso[pagina][id];
      guardar(progreso);
      refrescar();
    }
    ok.addEventListener("click", function () { marca("ok"); });
    no.addEventListener("click", function () { marca("no"); });

    det.addEventListener("toggle", function () {
      if (det.open && !ver.hidden) return;
    });

    if (progreso[pagina][id]) ver.hidden = true;
  }

  function iniciar() {
    var lista = document.querySelectorAll("details.checkpoint");
    Array.prototype.forEach.call(lista, function (det, i) {
      montar(det, i);
    });
    pintarBadge();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", iniciar);
  } else {
    iniciar();
  }
})();
