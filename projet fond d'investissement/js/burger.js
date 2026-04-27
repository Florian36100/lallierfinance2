// Burger menu functionality
const burger = document.querySelector('.burger');
const navLinks = document.querySelector('.nav-links');
const navLinkItems = document.querySelectorAll('.nav-links a');

burger.addEventListener('click', () => {
  // Toggle navigation
  navLinks.classList.toggle('nav-active');

  // Animate burger
  burger.classList.toggle('toggle');
});

// Close menu when clicking on a link
navLinkItems.forEach(link => {
  link.addEventListener('click', () => {
    navLinks.classList.remove('nav-active');
    burger.classList.remove('toggle');
  });
});

// Close menu when clicking outside
document.addEventListener('click', (e) => {
  if (!burger.contains(e.target) && !navLinks.contains(e.target)) {
    navLinks.classList.remove('nav-active');
    burger.classList.remove('toggle');
  }
});
