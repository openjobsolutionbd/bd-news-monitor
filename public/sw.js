// Tech News — PWA service worker
// অ্যাপ অনলাইন ভিত্তিক: কিছুই জমা রাখা হয় না, সবসময় সার্ভার থেকে সর্বশেষটা আসে।

const CACHE_PREFIX = 'khoborer-khata-shell-';

self.addEventListener('install', () => self.skipWaiting());

self.addEventListener('activate', event => {
  // আগের সংস্করণগুলোর জমানো ফাইল মুছে ফেলা
  event.waitUntil(
    caches.keys().then(keys => Promise.all(
      keys.filter(key => key.startsWith(CACHE_PREFIX)).map(key => caches.delete(key))
    )).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET' || new URL(request.url).origin !== self.location.origin) return;

  // no-cache: প্রতিবার সার্ভারকে জিজ্ঞেস করে; ফাইল না বদলালে আবার নামায় না
  event.respondWith(
    fetch(request, { cache: 'no-cache' }).catch(err => {
      if (request.mode !== 'navigate') throw err;
      return new Response('<meta charset="utf-8"><p>ইন্টারনেট সংযোগ চালু করে আবার চেষ্টা করুন।</p>',
        { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
    })
  );
});
