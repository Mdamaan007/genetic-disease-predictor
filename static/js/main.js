document.addEventListener('DOMContentLoaded', function () {
  // Mobile menu toggle (keeps base.html code consistent)
  const mobileMenuButton = document.querySelector('.mobile-menu-button');
  const mobileMenu = document.querySelector('.mobile-menu');
  if (mobileMenuButton && mobileMenu) {
    mobileMenuButton.addEventListener('click', () => {
      mobileMenu.classList.toggle('hidden');
    });
  }

  // Optional: auto-hide flash messages after a few seconds
  const flashes = document.querySelectorAll('.flash, .alert, [role="alert"]');
  if (flashes.length) {
    setTimeout(() => flashes.forEach(f => f.style.display = 'none'), 6000);
  }
});
