(() => {
    const NOAH_GAMES_STORE = {
        status: 'coming_soon', // pre_registration or released only after confirmation
        packageName: 'com.noahgames.mini_games',
        badges: { de: '', en: '' } // Local paths to unmodified official release badges
    };
    const root = document.querySelector('#noah-games');
    const dialog = root.querySelector('dialog');
    const photo = dialog.querySelector('img');
    const caption = dialog.querySelector('#ng-caption');
    const close = dialog.querySelector('.ng-close');
    const arrows = dialog.querySelectorAll('[data-step]');
    const switches = root.querySelectorAll('.ng-languages button');
    const pictures = [...root.querySelectorAll('.ng-picture')];
    const status = root.querySelector('#ng-status');

    function language(lang) {
        const english = lang === 'en';
        document.documentElement.lang = lang;
        document.title = english ? 'Noah Games – 17 games for the whole family | OSRTIME'
            : 'Noah Games – 17 Spiele für die ganze Familie | OSRTIME';
        document.querySelector('.mobile-menu-btn').setAttribute('aria-label', english ? 'Menu' : 'Menü');
        switches.forEach(button => button.setAttribute('aria-pressed', button.lang === lang));
        document.querySelectorAll('[data-en]').forEach(node => {
            node.dataset.de ??= node.textContent;
            node.textContent = english ? node.dataset.en : node.dataset.de;
        });
        root.querySelectorAll('[data-alt]').forEach(img => {
            img.dataset.de ??= img.alt;
            img.alt = english ? img.dataset.alt : img.dataset.de;
        });
        pictures.forEach(button => {
            const img = button.querySelector('img');
            button.setAttribute('aria-label', (english ? 'Enlarge image – ' : 'Bild vergrößern – ') + img.alt);
        });
        close.setAttribute('aria-label', english ? 'Close' : 'Schließen');
        arrows[0].setAttribute('aria-label', english ? 'Previous image' : 'Vorheriges Bild');
        arrows[1].setAttribute('aria-label', english ? 'Next image' : 'Nächstes Bild');
        const store = NOAH_GAMES_STORE;
        if (store.status === 'released' || store.status === 'pre_registration') {
            const link = document.createElement('a');
            link.href = 'https://play.google.com/store/apps/details?id=' + encodeURIComponent(store.packageName);
            const released = store.status === 'released';
            link.textContent = released
                ? (english ? 'View on Google Play' : 'Bei Google Play ansehen')
                : (english ? 'Pre-register on Google Play' : 'Bei Google Play vorregistrieren');
            if (released && store.badges[lang]) {
                const badge = new Image();
                badge.alt = link.textContent;
                badge.src = store.badges[lang];
                link.replaceChildren(badge);
            }
            status.replaceChildren(link);
        }
    }
    switches.forEach(button => button.addEventListener('click', () => language(button.lang)));
    language(navigator.language.startsWith('de') ? 'de' : 'en');

    let group, index, opener, start;
    function show(step) {
        index = (index + step + group.length) % group.length;
        const button = group[index];
        photo.alt = button.querySelector('img').alt;
        photo.src = button.dataset.large;
        const name = button.closest('article')?.querySelector('h3,h4')?.textContent;
        caption.textContent = group.length === 1 ? 'Noah Games' :
            (index + 1) + ' / ' + group.length + ' · ' + (name || (root.lang === 'de' ? 'Elternmodus' : 'Parental controls'));
    }
    pictures.forEach(button => button.addEventListener('click', () => {
        opener = button;
        group = pictures.filter(item => item.dataset.group === button.dataset.group);
        index = group.indexOf(button);
        arrows.forEach(arrow => arrow.hidden = group.length === 1);
        show(0);
        dialog.showModal();
    }));
    close.addEventListener('click', () => dialog.close());
    dialog.addEventListener('close', () => opener.focus({preventScroll: true}));
    arrows.forEach(arrow => arrow.addEventListener('click', () => show(Number(arrow.dataset.step))));
    dialog.addEventListener('keydown', event => {
        if (event.key === 'ArrowLeft') show(-1);
        if (event.key === 'ArrowRight') show(1);
    });
    photo.addEventListener('touchstart', event => {
        start = event.touches.length === 1 ? event.touches[0] : null;
    }, {passive: true});
    photo.addEventListener('touchend', event => {
        if (!start) return;
        const end = event.changedTouches[0];
        const dx = end.clientX - start.clientX;
        if (Math.abs(dx) > Math.max(45, Math.abs(end.clientY - start.clientY))) show(dx < 0 ? 1 : -1);
        start = null;
    });
})();
