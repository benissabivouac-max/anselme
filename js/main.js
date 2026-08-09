(function () {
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

  var tabs = Array.prototype.slice.call(document.querySelectorAll('.tab'));
  var sections = tabs.map(function (tab) {
    return document.getElementById(tab.dataset.target);
  });

  tabs.forEach(function (tab, i) {
    tab.addEventListener('click', function () {
      setActiveTab(tab);
      var target = sections[i];
      if (target) {
        var offset = target.getBoundingClientRect().top + window.scrollY - 160;
        window.scrollTo({ top: offset, behavior: 'smooth' });
      }
    });
  });

  function setActiveTab(tab) {
    tabs.forEach(function (t) {
      t.classList.remove('active');
    });
    tab.classList.add('active');
    tab.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'center' });
  }

  var ticking = false;
  window.addEventListener('scroll', function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      var scrollPos = window.scrollY + 180;
      var currentIndex = 0;
      sections.forEach(function (section, i) {
        if (section && section.offsetTop <= scrollPos) {
          currentIndex = i;
        }
      });
      if (!tabs[currentIndex].classList.contains('active')) {
        setActiveTab(tabs[currentIndex]);
      }
      ticking = false;
    });
  });

  var deliveryPickupBtns = Array.prototype.slice.call(document.querySelectorAll('.order-toggle-btn'));
  deliveryPickupBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      deliveryPickupBtns.forEach(function (b) {
        b.classList.remove('active');
      });
      btn.classList.add('active');
    });
  });
})();
