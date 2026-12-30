document.addEventListener('DOMContentLoaded', () => {
    const mobileBtn = document.querySelector('.mobile-menu-btn');
    const header = document.querySelector('.global-header');
    if (mobileBtn && header) {
        const setOpen = open => {
            header.classList.toggle('menu-open', open);
            mobileBtn.setAttribute('aria-expanded', String(open));
        };
        setOpen(false);
        document.addEventListener('keydown', event => {
            if (event.key === 'Escape' && header.classList.contains('menu-open')) {
                setOpen(false);
                mobileBtn.focus();
            }
        });
        document.querySelector('.languages')?.addEventListener('toggle', event => {
            if (event.target.open) setOpen(false);
        });
        mobileBtn.addEventListener('click', () => {
            setOpen(!header.classList.contains('menu-open'));
        });
        header.querySelectorAll('.mobile-nav a').forEach((link) => {
            link.addEventListener('click', () => {
                setOpen(false);
            });
        });
    }
});
