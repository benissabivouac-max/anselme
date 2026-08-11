(function () {
  'use strict';

  /* ---------- side drawer ---------------------------------------------- */

  var burgerBtn = document.getElementById('burgerBtn');
  var sideMenu = document.getElementById('sideMenu');
  var sideMenuOverlay = document.getElementById('sideMenuOverlay');
  var sideMenuClose = document.getElementById('sideMenuClose');

  function openMenu() {
    sideMenu.classList.add('open');
    sideMenuOverlay.classList.add('open');
  }

  function closeMenu() {
    sideMenu.classList.remove('open');
    sideMenuOverlay.classList.remove('open');
  }

  burgerBtn.addEventListener('click', openMenu);
  sideMenuClose.addEventListener('click', closeMenu);
  sideMenuOverlay.addEventListener('click', closeMenu);

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeMenu();
  });

  /* ---------- category navigation --------------------------------------- */

  var tabsNav = document.getElementById('tabs');
  var menunav = document.getElementById('menunav');
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.tab'));
  var sections = tabs.map(function (tab) {
    return document.getElementById(tab.dataset.target);
  });

  /* Above 960px the categories are a vertical rail beside the menu; below
     that they are a horizontal strip stuck to the top of the viewport. The
     two need different scrolling and different jump offsets. */
  var railQuery = window.matchMedia('(min-width: 960px)');
  function isRail() { return railQuery.matches; }

  function jumpOffset() {
    if (isRail()) return 24;
    return (menunav ? menunav.getBoundingClientRect().height : 110) + 14;
  }

  var suppressSpy = false;
  var suppressTimer = null;

  tabs.forEach(function (tab, i) {
    tab.addEventListener('click', function () {
      setActiveTab(tab);

      /* the smooth scroll below would otherwise fire the spy mid-flight and
         snap the highlight to whatever section it passed through */
      suppressSpy = true;
      if (suppressTimer) clearTimeout(suppressTimer);
      suppressTimer = setTimeout(function () { suppressSpy = false; }, 700);

      var target = sections[i];
      if (!target) return;
      var top = target.getBoundingClientRect().top + window.scrollY - jumpOffset();
      window.scrollTo({ top: top, behavior: 'smooth' });
    });
  });

  function revealTab(tab) {
    if (!tabsNav) return;
    var navRect = tabsNav.getBoundingClientRect();
    var tabRect = tab.getBoundingClientRect();

    if (isRail()) {
      if (tabsNav.scrollHeight <= tabsNav.clientHeight) return;
      var dy = (tabRect.top + tabRect.height / 2) - (navRect.top + navRect.height / 2);
      tabsNav.scrollTo({ top: tabsNav.scrollTop + dy, behavior: 'smooth' });
    } else {
      if (tabsNav.scrollWidth <= tabsNav.clientWidth) return; /* wrapped, nothing to scroll */
      var dx = (tabRect.left + tabRect.width / 2) - (navRect.left + navRect.width / 2);
      tabsNav.scrollTo({ left: tabsNav.scrollLeft + dx, behavior: 'smooth' });
    }
  }

  function setActiveTab(tab) {
    tabs.forEach(function (t) {
      t.classList.remove('active');
      t.removeAttribute('aria-current');
    });
    tab.classList.add('active');
    tab.setAttribute('aria-current', 'true');
    revealTab(tab);
  }

  /* ---------- highlight the category you are reading -------------------- */

  var ticking = false;

  function syncActiveTab() {
    var threshold = jumpOffset() + 24;
    var currentIndex = 0;

    sections.forEach(function (section, i) {
      if (section && section.getBoundingClientRect().top <= threshold) {
        currentIndex = i;
      }
    });

    if (!tabs[currentIndex].classList.contains('active')) {
      setActiveTab(tabs[currentIndex]);
    }
  }

  window.addEventListener('scroll', function () {
    if (suppressSpy || ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      syncActiveTab();
      ticking = false;
    });
  }, { passive: true });

  window.addEventListener('resize', function () {
    if (!suppressSpy) syncActiveTab();
  }, { passive: true });

  /* ---------- delivery / pickup ----------------------------------------- */

  var toggleBtns = Array.prototype.slice.call(document.querySelectorAll('.order-toggle-btn'));
  toggleBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      toggleBtns.forEach(function (b) {
        b.classList.remove('active');
        b.setAttribute('aria-pressed', 'false');
      });
      btn.classList.add('active');
      btn.setAttribute('aria-pressed', 'true');
    });
  });
})();
