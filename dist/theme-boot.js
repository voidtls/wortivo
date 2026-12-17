/*
 * DEUTSCH FAST TRACK — тема до первой отрисовки (без мерцания).
 * Подключается синхронно в <head> (не inline: CSP script-src 'self'). Читает зеркало выбора темы из localStorage
 * (пишет src/services/app/theme.ts), ставит data-theme="light|dark", color-scheme и meta theme-color.
 * Цвета и ключ должны совпадать с src/services/app/theme.ts и src/styles/tokens.css.
 */
(function () {
  var COLORS = { light: '#f6f5f2', dark: '#14161a' };
  var pref = 'system';
  try {
    var v = localStorage.getItem('dft-theme');
    if (v === 'light' || v === 'dark' || v === 'system') pref = v;
  } catch (e) {
    /* хранилище недоступно — системная тема */
  }
  var dark = pref === 'dark' || (pref === 'system' && !!window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
  var theme = dark ? 'dark' : 'light';
  var root = document.documentElement;
  root.setAttribute('data-theme', theme);
  root.setAttribute('data-theme-pref', pref);
  root.style.colorScheme = theme;
  var metas = document.querySelectorAll('meta[name="theme-color"]');
  for (var i = 0; i < metas.length; i++) metas[i].parentNode.removeChild(metas[i]);
  var meta = document.createElement('meta');
  meta.name = 'theme-color';
  meta.content = COLORS[theme];
  document.head.appendChild(meta);
})();
