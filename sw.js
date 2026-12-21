/**
 * BrightCity PWA / Android APK Service Worker
 * Network-First strategiyasi: GitHub'dagi yangilanishlar ilovada darhol ko'rinadi,
 * internet uzilganda esa keshlangan asosiy interfeys ochiladi.
 */
const CACHE_NAME = 'brightcity-app-v1';
const APP_SHELL = [
    './',
    './index.html',
    './manifest.json',
    './icon.svg'
];

self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then((cache) => cache.addAll(APP_SHELL))
            .then(() => self.skipWaiting())
    );
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((keys) =>
            Promise.all(
                keys
                    .filter((key) => key !== CACHE_NAME)
                    .map((key) => caches.delete(key))
            )
        ).then(() => self.clients.claim())
    );
});

self.addEventListener('fetch', (event) => {
    const req = event.request;

    // Faqat GET so'rovlarni keshlaymiz (POST AI/Firebase so'rovlarga tegmaymiz)
    if (req.method !== 'GET') return;

    const url = new URL(req.url);
    // Tashqi API, Firebase, Render va xarita plitkalarini to'g'ridan-to'g'ri tarmoqdan olamiz
    if (url.origin !== self.location.origin) return;

    event.respondWith(
        fetch(req)
            .then((networkRes) => {
                if (networkRes && networkRes.status === 200) {
                    const copy = networkRes.clone();
                    caches.open(CACHE_NAME).then((cache) => cache.put(req, copy)).catch(() => {});
                }
                return networkRes;
            })
            .catch(() => caches.match(req).then((cached) => cached || caches.match('./index.html')))
    );
});
