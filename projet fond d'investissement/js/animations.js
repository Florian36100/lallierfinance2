// Intersection Observer for scroll animations
document.addEventListener('DOMContentLoaded', () => {
  // Observe sections for fade-in animations
  const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -100px 0px'
  };

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
      }
    });
  }, observerOptions);

  // Animate cards and sections
  const animatedElements = document.querySelectorAll(
    '.avantage-card, .service-card, .point, .stat-box, .step'
  );

  animatedElements.forEach((el, index) => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(30px)';
    el.style.transition = `all 0.6s ease ${index * 0.1}s`;
    observer.observe(el);
  });

  // Counter animation for stats
  const animateCounter = (element, target, duration = 2000) => {
    const start = 0;
    const increment = target / (duration / 16);
    let current = start;

    const timer = setInterval(() => {
      current += increment;
      if (current >= target) {
        element.textContent = target;
        clearInterval(timer);
      } else {
        element.textContent = Math.floor(current);
      }
    }, 16);
  };

  // Observe hero stats for counter animation
  const statsObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting && !entry.target.classList.contains('animated')) {
        entry.target.classList.add('animated');

        // Animate the number if it's a stat
        const statNumber = entry.target.querySelector('.stat-number');
        if (statNumber) {
          const text = statNumber.textContent;
          const number = parseFloat(text.replace(/[^0-9.]/g, ''));
          if (!isNaN(number) && number > 1) {
            statNumber.textContent = '0';
            setTimeout(() => {
              let current = 0;
              const increment = number / 50;
              const timer = setInterval(() => {
                current += increment;
                if (current >= number) {
                  statNumber.textContent = text;
                  clearInterval(timer);
                } else {
                  statNumber.textContent = current.toFixed(1) + text.replace(/[0-9.]/g, '');
                }
              }, 30);
            }, 500);
          }
        }
      }
    });
  }, { threshold: 0.5 });

  document.querySelectorAll('.stat-item, .stat-box').forEach(stat => {
    statsObserver.observe(stat);
  });

  // Parallax effect on hero - Disabled to fix scroll issues
  // window.addEventListener('scroll', () => {
  //   const scrolled = window.pageYOffset;
  //   const hero = document.querySelector('.hero');
  //   if (hero && scrolled < hero.offsetHeight) {
  //     hero.style.transform = `translateY(${scrolled * 0.5}px)`;
  //   }
  // });

  // Navbar background on scroll
  const navbar = document.querySelector('.navbar');
  window.addEventListener('scroll', () => {
    if (window.scrollY > 50) {
      navbar.style.boxShadow = '0 4px 20px rgba(0, 0, 0, 0.15)';
    } else {
      navbar.style.boxShadow = '0 2px 15px rgba(0, 0, 0, 0.1)';
    }
  });
});
