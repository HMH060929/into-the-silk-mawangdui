/* One background track per top-level document; chapter links never reload it. */
(() => {
  'use strict';
  if (window.SilkAudio || !window.SILK_MEDIA) return;
  // Detail pages opened in the home reader share the parent's continuous track.
  try { if (window.parent !== window && window.parent.SilkAudio) return; } catch (_) { /* standalone */ }
  const audio = document.createElement('audio');
  audio.id = 'silk-bgm';
  audio.loop = true;
  audio.preload = 'auto';
  audio.volume = 0.35;
  audio.src = window.SILK_MEDIA.backgroundMusic;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'silk-music';
  button.innerHTML = '<svg class="music-icon" viewBox="0 0 20 20" aria-hidden="true"><path class="music-play" d="M6 3.5 16 10 6 16.5Z"/><path class="music-pause" d="M5 4h3v12H5zM12 4h3v12h-3z"/></svg><span class="music-label">开启音乐</span>';
  document.body.append(audio);
  const menu = document.getElementById('chapter-toggle');
  if (menu) menu.before(button);
  else document.body.append(button);
  const label = button.querySelector('.music-label');
  let preference = 'play';
  let savedTime = 0;
  let pending = false;
  let failed = false;
  let restored = false;
  let ready = !document.body.classList.contains('intro-pending');
  try {
    const saved = JSON.parse(sessionStorage.getItem('silk-bgm-state') || 'null');
    if (saved) { preference = saved.preference === 'pause' ? 'pause' : 'play'; savedTime = saved.track === audio.src ? Number(saved.time) || 0 : 0; }
  } catch (_) { /* Music also works with storage disabled. */ }
  function save() {
    try { sessionStorage.setItem('silk-bgm-state', JSON.stringify({ preference, time: audio.currentTime, track: audio.src })); } catch (_) { /* optional */ }
  }
  function render() {
    const playing = !audio.paused && !audio.ended && !failed;
    button.dataset.state = playing ? 'playing' : failed ? 'error' : preference === 'pause' ? 'paused' : 'waiting';
    label.textContent = playing ? '音乐播放中' : failed ? '音乐重试' : preference === 'pause' ? '音乐已停' : '开启音乐';
    button.setAttribute('aria-pressed', String(playing));
    button.setAttribute('aria-label', playing ? '暂停背景音乐' : failed ? '重试播放背景音乐' : '播放背景音乐');
    button.title = playing ? '暂停背景音乐' : preference === 'pause' ? '继续背景音乐' : '首次操作页面后开启音乐';
  }
  async function play() {
    if (!ready || pending || preference === 'pause') return;
    pending = true;
    try { await audio.play(); failed = false; }
    catch (error) { failed = error.name !== 'NotAllowedError' && error.name !== 'AbortError'; }
    finally {
      pending = false;
      if (preference === 'pause') audio.pause();
      render();
    }
  }
  audio.addEventListener('loadedmetadata', () => {
    if (!restored && Number.isFinite(audio.duration) && savedTime > 0) audio.currentTime = savedTime % audio.duration;
    restored = true;
  });
  for (const event of ['play', 'playing', 'pause', 'ended']) audio.addEventListener(event, render);
  audio.addEventListener('error', () => { failed = true; render(); });
  button.addEventListener('click', () => {
    if (!audio.paused || pending) { preference = 'pause'; audio.pause(); }
    else { preference = 'play'; if (failed) { failed = false; audio.load(); } play(); }
    render(); save();
  });
  // A click/touch/key anywhere can unlock playback; a deliberate pause is respected.
  function unlock(event) {
    if (event.target instanceof Element && event.target.closest('.silk-music')) return;
    if (event.type === 'keydown' && (event.ctrlKey || event.metaKey || event.altKey || ['Shift','Control','Alt','Meta','Escape'].includes(event.key))) return;
    if (preference === 'play' && audio.paused && !failed) play();
  }
  document.addEventListener('pointerdown', unlock, { passive: true });
  document.addEventListener('click', unlock);
  document.addEventListener('keydown', unlock);
  window.addEventListener('pagehide', () => { save(); audio.pause(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden) save(); });
  window.addEventListener('pageshow', () => { if (preference === 'play') play(); });
  window.addEventListener('silk:entered', () => { ready = true; if (preference === 'play') play(); }, { once: true });
  window.SilkAudio = { audio, button };
  render();
  if (preference === 'play') play();
})();
