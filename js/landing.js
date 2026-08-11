(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* --- sticky header reveals once the hero is scrolled past ------------- */
  var header = document.getElementById('siteheader');
  var hero = document.querySelector('.hero');

  if (header && hero && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      header.classList.toggle('is-visible', !entries[0].isIntersecting);
    }, { rootMargin: '-70% 0px 0px 0px' }).observe(hero);
  } else if (header) {
    header.classList.add('is-visible');
  }

  /* --- the tray assembles itself, bottom layer first -------------------- */
  var tray = document.getElementById('tray');

  if (tray) {
    if (reduceMotion || !('IntersectionObserver' in window)) {
      tray.classList.add('is-built');
    } else {
      var trayObserver = new IntersectionObserver(function (entries, obs) {
        if (entries[0].isIntersecting) {
          tray.classList.add('is-built');
          obs.disconnect();
        }
      }, { threshold: 0.3 });
      trayObserver.observe(tray);
    }
  }
})();
