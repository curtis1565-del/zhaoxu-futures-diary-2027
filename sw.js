// 離線快取（只有放上 https 網站時才會啟用；直接點兩下開 index.html 不會用到這個檔）
// 有網路時拿最新版，沒網路時用上次存的版本。
// 同一個網域底下還有別本日記，快取名稱一律 zhaoxu-futures-diary-2027- 開頭，清舊快取時也只清自己的
const PREFIX = 'zhaoxu-futures-diary-2027-';
const CACHE = PREFIX + 'v10';
const LIBS = PREFIX + 'libs2';   // 字型、圖表等外部程式庫另外放，換版時不用重抓
const ASSETS = ['./', './index.html', './manifest.webmanifest', './icons/apple-touch-icon.png', './icons/favicon-64.png', './icons/icon-192.png', './icons/icon-512.png'];
const LIB_HOSTS = ['fonts.googleapis.com', 'fonts.gstatic.com', 'cdn.jsdelivr.net'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS))); self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith(PREFIX) && k !== CACHE && k !== LIBS).map(k => caches.delete(k)))));
  self.clients.claim();
});
self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET') return;
  if (LIB_HOSTS.includes(url.hostname)) { // 外部程式庫：先用存的，背景再更新；抓不到就讓頁面用備案
    e.respondWith(caches.open(LIBS).then(c => c.match(req).then(old => {
      const hit = old && old.type === 'opaque' && req.mode === 'cors' ? null : old;   // 有檢查碼的程式庫，不能拿看不到內容的舊快取來用
      const net = fetch(req).then(res => { if (res.ok || res.type === 'opaque') c.put(req, res.clone()); return res; });
      return hit || net;
    })));
    return;
  }
  if (url.origin !== location.origin) return;
  const key = req.mode === 'navigate' ? './index.html' : req;
  e.respondWith( // 打開頁面時一律跟伺服器確認有沒有新版，不吃瀏覽器的舊快取
    fetch(req.mode === 'navigate' ? new Request(req.url, { cache: 'no-cache' }) : req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(key, copy)); }
      return res;
    }).catch(() => caches.match(key).then(hit => hit || caches.match('./index.html')))
  );
});
