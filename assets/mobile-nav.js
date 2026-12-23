const mobileMenu = document.querySelector('.mobile-nav');
const mobileMenuToggle = mobileMenu.querySelector('summary');

mobileMenu.addEventListener('click', (event) => {
    if (event.target.closest('a')) mobileMenu.open = false;
});

mobileMenu.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && mobileMenu.open) {
        mobileMenu.open = false;
        mobileMenuToggle.focus();
    }
});


const submenus = document.querySelectorAll('.desktop-nav details, .mobile-nav-panel details');
for (const menu of submenus) {
    menu.setAttribute('name', 'tco-navigation');
    // Ook voor browsers zonder ondersteuning voor gegroepeerde details.
    menu.querySelector('summary').addEventListener('click', () => {
        for (const other of submenus) {
            if (other !== menu) other.open = false;
        }
    });
}
