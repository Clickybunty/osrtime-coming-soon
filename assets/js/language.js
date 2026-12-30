(() => {
  const codes = JSON.parse(document.currentScript.dataset.languages);
  const key = 'osrtime.language.v1';
  const page = document.currentScript.dataset.route;
  function detect() {
    try {
      const value = localStorage.getItem(key);
      if (Object.hasOwn(codes, value)) return codes[value];
    } catch {}
    for (const tag of navigator.languages?.length ? navigator.languages : [navigator.language]) {
      const [code, script] = tag.toLowerCase().split('-');
      if (code === 'sr' && script === 'latn') continue;
      if (Object.values(codes).includes(code)) return code;
    }
    return codes[document.documentElement.lang];
  }
  const explicit = location.pathname.split('/')[1];
  const active = Object.values(codes).includes(explicit) ? explicit : detect();
  function bookmark() {
    if (page === '/' && location.hash === '#noah-games') {
      location.replace('/' + active + '/noah-games/' + location.search);
      return true;
    }
  }
  if (bookmark()) return;
  if (active !== explicit) {
    location.replace('/' + active + page + location.search + location.hash);
    return;
  }
  addEventListener('hashchange', bookmark);
  addEventListener('DOMContentLoaded', () => {
    const menu = document.querySelector('.languages');
    const trigger = menu.querySelector('summary');
    const links = [...menu.querySelectorAll('a')];
    const tabs = [...document.querySelectorAll('[role=tab]')];
    const faq = [...document.querySelectorAll('details:not(.languages)')];
    const state = new URLSearchParams(location.search);
    if (tabs.length && state.has('ngView')) {
      const [tab, ...opened] = state.get('ngView').split('.');
      tabs[Number(tab)]?.click();
      opened.forEach(i => { if (faq[i]) faq[i].open = true; });
    }
    function refresh() {
      for (const a of links) {
        const url = new URL(a.href);
        url.search = location.search;
        url.hash = location.hash;
        if (tabs.length) {
          const values = [tabs.findIndex(t => t.matches('[aria-selected=true]')), ...faq.flatMap((f,i)=>f.open?[i]:[])];
          if (values.length > 1 || values[0] > 0) url.searchParams.set('ngView', values.join('.'));
          else url.searchParams.delete('ngView');
        }
        a.href = url.href;
      }
    }
    refresh();
    addEventListener('pageshow', () => { menu.open = false; refresh(); });
    addEventListener('hashchange', refresh);
    menu.addEventListener('toggle', refresh);
    links.forEach(a => a.addEventListener('click', () => {
      refresh();
      try { localStorage.setItem(key,a.lang); } catch {}
    }));
    menu.addEventListener('keydown', e => {
      if (e.key === 'Escape') { menu.open = false; trigger.focus(); }
      if (!['ArrowDown','ArrowUp'].includes(e.key)) return;
      e.preventDefault();
      menu.open = true;
      const i = links.indexOf(document.activeElement);
      links[e.key === 'ArrowDown' ? (i+1)%links.length : (i<=0?links.length-1:i-1)].focus();
    });
    document.addEventListener('click', e => { if (!menu.contains(e.target)) menu.open = false; });
    menu.addEventListener('focusout', e => { if (e.relatedTarget && !menu.contains(e.relatedTarget)) menu.open = false; });
  });
})();
