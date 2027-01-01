(() => {
    // Supply confirmed URLs and localized labels only after store approval.
    const stores = [
        { id: 'googlePlay', status: 'coming_soon', url: null, labels: {}, badges: {} },
        { id: 'amazonFire', status: 'coming_soon', url: null, labels: {}, badges: {} },
        { id: 'galaxyStore', status: 'coming_soon', url: null, labels: {}, badges: {} }
    ];
    const root = document.querySelector('#noah-games');
    const dialog = root.querySelector('dialog');
    const photo = dialog.querySelector('img');
    const magnify = dialog.querySelector('.ng-magnify');
    const pan = dialog.querySelector('.ng-pan');
    function zoom(enabled) {
        magnify.setAttribute('aria-pressed', enabled);
        pan.classList.toggle('zoomed', enabled);
        pan.scrollLeft = enabled ? (pan.scrollWidth - pan.clientWidth) / 2 : 0;
        pan.scrollTop = enabled ? (pan.scrollHeight - pan.clientHeight) / 2 : 0;
    }
    magnify.addEventListener('click', () => zoom(!pan.classList.contains('zoomed')));
    const caption = dialog.querySelector('#ng-caption');
    const close = dialog.querySelector('.ng-close');
    const arrows = dialog.querySelectorAll('[data-step]');

    const pictures = [...root.querySelectorAll('.ng-picture')];
    const status = root.querySelector('#ng-status');

    {
        const lang = document.documentElement.lang;
        const links = [];
        for (const store of stores) {
            const released = store.status === 'released';
            if (!released && store.status !== 'pre_registration') continue;
            const label = store.id === 'googlePlay'
                ? (released ? status.dataset.release : status.dataset.register)
                : store.labels[lang];
            if (!label || !store.url?.startsWith('https://')) continue;
            const link = document.createElement('a');
            link.href = store.url;
            link.textContent = label;
            if (released && store.badges[lang]) {
                const badge = new Image();
                badge.alt = link.textContent;
                badge.src = store.badges[lang];
                link.replaceChildren(badge);
            }
            links.push(link);
        }
        if (links.length) status.replaceChildren(...links);
        root.querySelector('.ng-store-copy').replaceChildren(...Array.from(status.children, child => child.cloneNode(true)));
    }
    const tabs = [...root.querySelectorAll('[role=tab]')];
    const panels = [...root.querySelectorAll('.ng-lesson')];
    function selectTopic(active) {
        tabs.forEach((tab, i) => {
            tab.setAttribute('aria-selected', i === active);
            tab.tabIndex = i === active ? 0 : -1;
            panels[i].hidden = i !== active;
        });
        tabs[active].focus({preventScroll: true});
    }
    tabs.forEach((tab, i) => {
        tab.addEventListener('click', () => selectTopic(i));
        tab.addEventListener('keydown', event => {
            const positions = {
                Home: 0, End: tabs.length - 1,
                ArrowLeft: (i + tabs.length - 1) % tabs.length,
                ArrowRight: (i + 1) % tabs.length
            };
            if (!Object.hasOwn(positions, event.key)) return;
            event.preventDefault();
            selectTopic(positions[event.key]);
        });
    });

    function onSwipe(element, move, tap) {
        let start;
        element.addEventListener('touchstart', event => {
            start = event.touches.length === 1 ? event.touches[0] : null;
        }, {passive: true});
        element.addEventListener('touchcancel', () => { start = null; });
        element.addEventListener('touchend', event => {
            if (!start) return;
            const end = event.changedTouches[0];
            const dx = end.clientX - start.clientX;
            const dy = end.clientY - start.clientY;
            if (Math.abs(dx) > Math.max(45, Math.abs(dy))) {
                move(dx < 0 ? 1 : -1);
            } else if (tap && event.cancelable && Math.hypot(dx, dy) < 8) {
                // A browser may suppress the synthetic click after a frame change.
                event.preventDefault();
                tap();
            }
            start = null;
        });
    }
    panels.forEach(panel => {
        const frames = panel.querySelectorAll('figure');
        const captions = panel.querySelectorAll('.ng-task span');
        const compare = panel.querySelectorAll('[data-frame]');
        const heading = panel.querySelector('h3');
        const question = heading.textContent;
        const questionFrame = Number(panel.dataset.questionFrame || 0);
        const topic = document.getElementById(panel.getAttribute('aria-labelledby')).lastElementChild.textContent;
        let current = 0;
        function display(next) {
            current = (next + frames.length) % frames.length;
            heading.textContent = current === questionFrame ? question : topic;
            frames.forEach((figure, i) => {
                figure.hidden = captions[i].hidden = i !== current;
            });
            compare.forEach(button => button.setAttribute('aria-pressed', Number(button.dataset.frame) === current));
            panel.querySelector('output').textContent = (current + 1) + ' / ' + frames.length;
        }
        panel.querySelectorAll('[data-turn]').forEach(button => {
            button.addEventListener('click', () => display(current + Number(button.dataset.turn)));
        });
        compare.forEach(button => button.addEventListener('click', () => display(Number(button.dataset.frame))));
        onSwipe(panel.querySelector('.ng-frames'),
            step => display(current + step),
            () => frames[current].querySelector('button').click());
        display(0);
    });

    let group, index, opener;
    function show(step) {
        index = (index + step + group.length) % group.length;
        const button = group[index];
        zoom(false);
        photo.alt = button.querySelector('img').alt;
        photo.src = button.dataset.large;
        const name = button.closest('article, .ng-skill')?.querySelector('h3')?.textContent
            || button.closest('.ng-lesson')?.querySelector('h3')?.textContent;
        caption.textContent = group.length === 1 ? 'Noah Games' :
            (index + 1) + ' / ' + group.length + ' · ' + (button.dataset.group.startsWith('topic-') || button.dataset.group === 'parent' ? photo.alt : name || dialog.dataset.parents);
    }
    pictures.forEach(button => button.addEventListener('click', () => {
        opener = button;
        group = pictures.filter(item => item.dataset.group === button.dataset.group);
        index = group.indexOf(button);
        arrows.forEach(arrow => arrow.hidden = group.length === 1);
        show(0);
        opener.focus({preventScroll: true});
        dialog.showModal();
    }));
    close.addEventListener('click', () => dialog.close());
    dialog.addEventListener('close', () => {
        // Respect a new focus target if the browser delivered the close event late.
        if (document.activeElement === document.body) opener.focus({preventScroll: true});
    });
    arrows.forEach(arrow => arrow.addEventListener('click', () => show(Number(arrow.dataset.step))));
    dialog.addEventListener('keydown', event => {
        if (event.key === 'ArrowLeft') show(-1);
        if (event.key === 'ArrowRight') show(1);
    });
    // Chromium can suppress the next synthetic click after a swipe.
    dialog.querySelectorAll('.ng-controls button').forEach(button => {
        onSwipe(button, () => {}, () => button.click());
    });
    onSwipe(photo, step => {
        if (!pan.classList.contains('zoomed')) show(step);
    });
})();
