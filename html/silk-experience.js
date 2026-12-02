(() => {
  'use strict';
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const overlay = document.getElementById('intro-film');
  const video = document.getElementById('opening-film');
  const backdrop = overlay.querySelector('.intro-backdrop');
  const sound = overlay.querySelector('.intro-sound');
  const start = overlay.querySelector('.intro-start');
  const skip = overlay.querySelector('.intro-skip');
  // Preserve the original detail-page return anchors and shared chapter links.
  const returnTarget = document.getElementById(location.hash.slice(1));
  const formal = [...document.body.children].filter(el => !['SCRIPT','STYLE','NOSCRIPT'].includes(el.tagName) && el !== overlay);
  const originalInert = formal.map(el => el.inert);
  let entered = false;
  let watchdog;
  for (const el of formal) el.inert = true;
  document.documentElement.style.overflow = 'hidden';
  function enterSite() {
    if (entered) return;
    entered = true;
    clearTimeout(watchdog);
    // Keep the final decoded frame in place throughout the crossfade.
    video.pause();
    backdrop.pause();
    document.body.classList.remove('intro-pending');
    document.documentElement.style.overflow = '';
    formal.forEach((el, i) => { el.inert = originalInert[i]; });
    window.scrollTo({ top: returnTarget ? window.scrollY + returnTarget.getBoundingClientRect().top : 0, behavior: 'instant' });
    overlay.classList.add('is-leaving');
    overlay.inert = true;
    overlay.setAttribute('aria-hidden', 'true');
    window.dispatchEvent(new Event('silk:entered'));
    // transitionend plus a bounded fallback also covers background tabs.
    const hide = () => { overlay.hidden = true; };
    overlay.addEventListener('transitionend', hide, { once: true });
    setTimeout(hide, reducedMotion.matches ? 0 : 750);
    if (overlay.contains(document.activeElement)) document.getElementById('chapter-toggle').focus({ preventScroll: true });
  }
  async function playFilm() {
    start.hidden = true;
    sound.hidden = true;
    video.muted = false;
    video.defaultMuted = false;
    video.volume = .8;
    try { await video.play(); }
    catch (_) {
      if (entered) return;
      video.muted = true;
      try { await video.play(); }
      catch (_) { if (!entered) start.hidden = false; }
    }
    if (entered) { video.pause(); backdrop.pause(); return; }
    sound.hidden = video.paused || !video.muted;
  }
  video.muted = false;
  video.defaultMuted = false;
  video.volume = .8;
  video.controls = false;
  video.loop = false;
  video.disablePictureInPicture = true;
  video.setAttribute('controlslist', 'nodownload nofullscreen noremoteplayback');
  video.src = window.SILK_MEDIA.openingVideo;
  backdrop.src = video.src;
  backdrop.muted = true;
  backdrop.defaultMuted = true;
  backdrop.controls = false;
  backdrop.disablePictureInPicture = true;
  function syncBackdrop() {
    if (entered) return;
    if (backdrop.readyState && Math.abs(backdrop.currentTime - video.currentTime) > .3) backdrop.currentTime = video.currentTime;
    if (!video.paused && backdrop.paused) backdrop.play().catch(() => {});
  }
  video.addEventListener('ended', enterSite, { once: true });
  video.addEventListener('error', enterSite, { once: true });
  video.addEventListener('playing', () => {
    if (entered) { video.pause(); return; }
    clearTimeout(watchdog); start.hidden = true; sound.hidden = !video.muted; syncBackdrop();
  });
  video.addEventListener('timeupdate', syncBackdrop);
  video.addEventListener('pause', () => backdrop.pause());
  video.addEventListener('volumechange', () => { sound.hidden = entered || video.paused || !video.muted; });
  sound.addEventListener('click', playFilm);
  start.addEventListener('click', playFilm);
  skip.addEventListener('click', enterSite);
  overlay.addEventListener('keydown', event => { if (event.key === 'Escape') enterSite(); });
  // If loading stalls, leave a clear route into the complete site.
  watchdog = setTimeout(() => { if (!entered && video.paused) start.hidden = false; }, 8000);
  if (returnTarget) {
    video.autoplay = false;
    enterSite();
    overlay.hidden = true;
  } else playFilm();

  const trigger = document.getElementById('chapter-toggle');
  const dialog = document.getElementById('chapter-dialog');
  const close = dialog.querySelector('.chapter-close');
  const list = dialog.querySelector('ol');
  const chapters = [...document.querySelectorAll('#main-content > section[data-chapter]')];
  // Derive numbering and destinations from the six actual sections.
  list.replaceChildren(...chapters.map((section, index) => {
    const item = document.createElement('li');
    const link = document.createElement('a');
    link.href = '#' + section.id;
    const number = document.createElement('span'); number.className = 'chapter-number'; number.textContent = String(index + 1).padStart(2, '0');
    const title = document.createElement('strong'); title.textContent = section.dataset.chapter;
    const english = document.createElement('small'); english.lang = 'en'; english.textContent = section.dataset.english;
    link.append(number, title, english); item.append(link); return item;
  }));
  let savedY = 0;
  let menuOpen = false;
  let restoreStyle = '';
  function openMenu() {
    if (menuOpen) return;
    savedY = window.scrollY;
    restoreStyle = document.body.getAttribute('style') || '';
    const scrollbar = window.innerWidth - document.documentElement.clientWidth;
    document.body.style.position = 'fixed';
    document.body.style.top = '-' + savedY + 'px';
    document.body.style.width = '100%';
    if (scrollbar) document.body.style.paddingRight = scrollbar + 'px';
    menuOpen = true;
    trigger.setAttribute('aria-expanded', 'true');
    dialog.showModal();
    dialog.querySelector('nav').scrollTop = 0;
    // The same music button stays operable in the modal's top layer.
    if (window.SilkAudio) close.before(window.SilkAudio.button);
    close.focus({ preventScroll: true });
  }
  function restoreMenu() {
    if (!menuOpen) return;
    menuOpen = false;
    document.body.setAttribute('style', restoreStyle);
    trigger.setAttribute('aria-expanded', 'false');
    window.scrollTo({ top: savedY, behavior: 'instant' });
    if (window.SilkAudio) trigger.before(window.SilkAudio.button);
    trigger.focus({ preventScroll: true });
  }
  trigger.addEventListener('click', openMenu);
  close.addEventListener('click', () => { dialog.close(); restoreMenu(); });
  dialog.addEventListener('close', restoreMenu);
  dialog.addEventListener('cancel', event => { event.preventDefault(); dialog.close(); restoreMenu(); });
  // The three-realms reading sequence uses scroll snap. Suspend it for a
  // deliberate chapter jump so a nearby scene cannot capture the destination.
  let chapterJump = false;
  let originalSnap = '';
  function resumeReadingSnap(event) {
    if (!chapterJump || dialog.open) return;
    if (event.type === 'keydown' && !['ArrowDown','ArrowUp','PageDown','PageUp','Home','End',' '].includes(event.key)) return;
    chapterJump = false;
    document.documentElement.style.scrollSnapType = originalSnap;
  }
  window.addEventListener('wheel', resumeReadingSnap, { passive: true });
  window.addEventListener('touchmove', resumeReadingSnap, { passive: true });
  window.addEventListener('keydown', resumeReadingSnap);
  list.addEventListener('click', event => {
    const link = event.target.closest('a');
    if (!link) return;
    const target = document.getElementById(link.hash.slice(1));
    if (!target) return;
    event.preventDefault();
    dialog.close();
    restoreMenu();
    history.replaceState(null, '', link.hash);
    requestAnimationFrame(() => {
      if (!chapterJump) originalSnap = document.documentElement.style.scrollSnapType;
      chapterJump = true;
      document.documentElement.style.scrollSnapType = 'none';
      window.scrollTo({ top: window.scrollY + target.getBoundingClientRect().top, behavior: reducedMotion.matches ? 'instant' : 'smooth' });
      target.setAttribute('tabindex', '-1');
      target.focus({ preventScroll: true });
    });
  });
})();
