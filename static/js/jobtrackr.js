
// Navbar shadow on scroll + reveal-on-scroll animations
(function () {
  const nav = document.querySelector('.jt-nav');

  const onScroll = () => {
    nav && nav.classList.toggle('scrolled', window.scrollY > 8);
  };

  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  const items = document.querySelectorAll('.jt-reveal');

  if (!('IntersectionObserver' in window)) {
    items.forEach(el => el.classList.add('in'));
    return;
  }

  const io = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.classList.add('in');
        io.unobserve(e.target);
      }
    });
  }, { threshold: 0.12 });

  items.forEach(el => io.observe(el));

  // Close mobile menu after clicking a link
  document.querySelectorAll('#jtNav .nav-link').forEach(l =>
    l.addEventListener('click', () => {
      const c = document.getElementById('jtNav');

      if (c.classList.contains('show')) {
        bootstrap.Collapse.getOrCreateInstance(c).hide();
      }
    })
  );
})();
