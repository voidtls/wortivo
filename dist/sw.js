/* DEUTSCH FAST TRACK service worker — сгенерирован scripts/gen-sw.mjs */
const CACHE = 'dft-0.5.7-e33ba10cd938';
const PRECACHE = ["./","./_headers","./assets/Card-DCRZNiEZ.js","./assets/DataScreen-CoI_M6Cq.js","./assets/ErrorsScreen-BH_qTlmZ.js","./assets/GrammarScreen-Ca9kyOWW.js","./assets/GrammarTopicScreen-BxH_7KyH.js","./assets/LessonPlayer-DkvCjWWm.js","./assets/NodeInfo-CMbYSBhC.js","./assets/PracticeHub-DMwwbGsX.js","./assets/PracticePlayer-DPVPmsDo.js","./assets/ProgressScreen-DmhDEwlE.js","./assets/ReviewPlayer-bI_g57uL.js","./assets/SessionRunner-eQto54EK.js","./assets/SettingsScreen-QnUxjWbv.js","./assets/SubtopicScreen-CPMkfj6o.js","./assets/SubtopicScreen-DfdYcqC9.css","./assets/VocabScreen-Bd8qlkED.js","./assets/WordAside-BHc9P1Rb.js","./assets/answerLeak-EnchESR0.js","./assets/hintProps-qXk09NUO.js","./assets/index-B0be2XUd.js","./assets/index-uadtzYXq.css","./assets/itemText-B_XbQN-P.js","./assets/pack-CdERClnV.js","./assets/practiceSet-Bphxbszv.js","./assets/resume-DNxhL-De.js","./assets/tabOwner-Cw-DMUJl.js","./assets/usePractice-D9LBKoBL.js","./assets/validation-DH8vYsrI.js","./icon-180.png","./icon-192.png","./icon-512.png","./icon.svg","./index.html","./manifest.webmanifest","./theme-boot.js"];
// Отметка полной установки кеша (время): по ней при активации находится предыдущая версия (0.5.0, см. activate).
const MARK = './__dft-installed__';
self.addEventListener('install', (e) => {
  // cache: 'reload' — мимо HTTP-кеша браузера: простой сервер (python http.server) не шлёт Cache-Control, и без этого
  // в кеш новой версии мог попасть эвристически «свежий» index.html старой версии (ссылки на удалённые файлы).
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(PRECACHE.map((u) => new Request(u, { cache: 'reload' }))).then(() => c.put(MARK, new Response(String(Date.now()))))));
});
self.addEventListener('message', (e) => {
  if (!e.data) return;
  if (e.data.type === 'SKIP_WAITING') self.skipWaiting();
  // Страница спрашивает, из этой ли версии её код (аудит 0.3.0 A-04): если да — ждать нечего, страница уже новая.
  if (e.data.type === 'HAS_ASSET' && e.ports && e.ports[0]) {
    const want = new URL(e.data.url, self.location).pathname;
    e.ports[0].postMessage({ has: PRECACHE.some((u) => new URL(u, self.location).pathname === want) });
  }
});
// 0.5.0 (дир. §31, R35, сценарий №17): кеш ПРЕДЫДУЩЕЙ версии не удаляется сразу. Вкладка, открытая до обновления,
// продолжает работать на старом коде и подгружает его ленивые модули (экраны) — их нет на сервере после замены файлов.
// Раньше activate удалял все старые кеши, и такой переход в старой вкладке ломал страницу. Теперь хранится одна
// предыдущая версия (самая свежая по отметке установки, затем по числу файлов); всё более старое удаляется.
async function cleanup() {
  const keys = (await caches.keys()).filter((k) => k.startsWith('dft-') && k !== CACHE);
  const info = await Promise.all(keys.map(async (k) => {
    const c = await caches.open(k);
    const m = await c.match(MARK);
    const t = m ? Number(await m.text()) || 0 : 0;
    return { k, t, n: (await c.keys()).length };
  }));
  info.sort((a, b) => b.t - a.t || b.n - a.n);
  const keep = info.length && info[0].n > 0 ? info[0].k : null;
  await Promise.all(info.filter((x) => x.k !== keep).map((x) => caches.delete(x.k)));
}
self.addEventListener('activate', (e) => {
  e.waitUntil(cleanup().then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  if (req.mode === 'navigate') {
    // Страница — всегда с проверкой у сервера (no-cache): после замены файлов новой версией не взять старый index.html.
    // Офлайн — index.html СВОЕЙ версии (аудит 0.3.0 A-04: caches.match по всем кешам мог вернуть старую версию).
    const opts = { ignoreSearch: true, ignoreVary: true };
    e.respondWith(fetch(new Request(req, { cache: 'no-cache' })).catch(() => caches.open(CACHE).then((c) => c.match('./index.html', opts)).then((r) => r || caches.match('./index.html', opts)).then((r) => r || caches.match('./'))));
    return;
  }
  e.respondWith(caches.open(CACHE).then((c) => c.match(req, { ignoreSearch: true, ignoreVary: true })).then((hit) => hit || caches.match(req, { ignoreSearch: true, ignoreVary: true })).then((hit) => hit || fetch(req)));
});
