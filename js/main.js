(function () {
  "use strict";

  /* ---------- Language toggle ---------- */
  var langToggle = document.getElementById("langToggle");
  var translatable = document.querySelectorAll("[data-en]");
  var stored = localStorage.getItem("anselme-lang");
  var currentLang = stored === "fr" ? "fr" : "en";

  function applyLanguage(lang) {
    translatable.forEach(function (el) {
      if (!el.dataset.fr) {
        el.dataset.fr = el.innerHTML;
      }
      el.innerHTML = lang === "en" ? el.dataset.en : el.dataset.fr;
    });
    document.documentElement.lang = lang;
    document.querySelector(".lang-fr").classList.toggle("active", lang === "fr");
    document.querySelector(".lang-en").classList.toggle("active", lang === "en");
    localStorage.setItem("anselme-lang", lang);
    currentLang = lang;
  }

  if (currentLang === "en") {
    applyLanguage("en");
  }

  langToggle.addEventListener("click", function () {
    applyLanguage(currentLang === "fr" ? "en" : "fr");
  });

  /* ---------- Nav scroll state ---------- */
  var nav = document.getElementById("nav");
  function onScroll() {
    nav.classList.toggle("scrolled", window.scrollY > 12);
  }
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  /* ---------- Mobile menu ---------- */
  var burger = document.getElementById("burger");
  var navLinks = document.getElementById("navLinks");
  burger.addEventListener("click", function () {
    nav.classList.toggle("menu-open");
  });
  navLinks.addEventListener("click", function (e) {
    if (e.target.tagName === "A") {
      nav.classList.remove("menu-open");
    }
  });

  /* ---------- Magnetic buttons ---------- */
  var pointerFine = window.matchMedia("(pointer: fine)").matches;
  if (pointerFine) {
    document.querySelectorAll(".magnetic").forEach(function (el) {
      el.addEventListener("mousemove", function (e) {
        var rect = el.getBoundingClientRect();
        var x = e.clientX - rect.left - rect.width / 2;
        var y = e.clientY - rect.top - rect.height / 2;
        el.style.transform = "translate(" + x * 0.25 + "px, " + y * 0.25 + "px)";
      });
      el.addEventListener("mouseleave", function () {
        el.style.transform = "";
      });
    });
  }

  /* ---------- Scroll reveal ---------- */
  var revealEls = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.15, rootMargin: "0px 0px -60px 0px" }
    );
    revealEls.forEach(function (el) {
      observer.observe(el);
    });
  } else {
    revealEls.forEach(function (el) {
      el.classList.add("visible");
    });
  }
})();
