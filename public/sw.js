// খবরের খাতা — PWA service worker
// কেবল অ্যাপের স্থির ফাইল ক্যাশ হবে। news.json সবসময় নেটওয়ার্ক থেকে আসবে।

const CACHE_PREFIX = 'khoborer-khata-shell-';
const CACHE_VERSION = CACHE_PREFIX + 'v2';
const SCOPE_URL = new URL('./', self.registration.scope);

const SHELL_ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './fonts.css',
  './fonts/tiro-bangla-400-normal.woff2',
  './fonts/tiro-bangla-400-italic.woff2',
  './icons/favicon-16.png',
  './icons/favicon-32.png',
  './icons/apple-touch-icon.png',
  './icons/icon-72.png',
  './icons/icon-96.png',
  './icons/icon-128.png',
  './icons/icon-144.png',
  './icons/icon-152.png',
  './icons/icon-192.png',
  './icons/icon-384.png',
  './icons/icon-512.png',
  './icons/icon-maskable-192.png',
  './icons/icon-maskable-512.png'
].map(path => new URL(path, SCOPE_URL).href);

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_VERSION)
      .then(cache => cache.addAll(SHELL_ASSETS))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(
      keys
        .filter(key => key.startsWith(CACHE_PREFIX) && key !== CACHE_VERSION)
        .map(key => caches.delete(key))
    )).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin || !url.href.startsWith(SCOPE_URL.href)) return;

  // খবরের ডেটা কখনো ক্যাশ থেকে দেখানো হবে না।
  if (url.pathname.endsWith('/news.json')) {
    event.respondWith(fetch(request));
    return;
  }

  const isShellAsset = SHELL_ASSETS.includes(url.href);
  if (!isShellAsset && request.mode !== 'navigate') return;

  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request).catch(() => caches.match(new URL('./index.html', SCOPE_URL).href))
    );
    return;
  }

  event.respondWith(
    caches.match(request).then(cached => cached || fetch(request).then(response => {
      if (response && response.ok) {
        const copy = response.clone();
        event.waitUntil(caches.open(CACHE_VERSION).then(cache => cache.put(request, copy)));
      }
      return response;
    }))
  );
});
