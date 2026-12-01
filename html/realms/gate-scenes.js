/* Fourth realm only: align full-width interludes without changing native scrolling. */
(() => {
  const reader = document.querySelector('.reference-gate .rs-story--gate');
  if (!reader) return;
  const map = reader.querySelector(':scope > .folio-map');
  const scenes = [...reader.querySelectorAll('.gate-scene--transition')];
  let queued = false;
  function alignScenes() {
    const width = document.documentElement.clientWidth;
    for (const scene of scenes) {
      scene.style.setProperty('--gate-scene-width', `${width}px`);
      scene.style.setProperty('--gate-scene-offset', `${-scene.parentElement.getBoundingClientRect().left}px`);
    }
    refresh();
  }
  function refresh() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => {
      queued = false;
      const bounds = map.getBoundingClientRect();
      const crossing = matchMedia('(min-width: 701px)').matches && scenes.some(scene => {
        const rect = scene.getBoundingClientRect();
        return rect.top < bounds.bottom && rect.bottom > bounds.top;
      });
      map.classList.toggle('gate-scene-crossing', crossing);
      map.inert = crossing;
    });
  }
  addEventListener('scroll', refresh, { passive: true });
  addEventListener('resize', alignScenes, { passive: true });
  new ResizeObserver(alignScenes).observe(reader);
  alignScenes();
})();
