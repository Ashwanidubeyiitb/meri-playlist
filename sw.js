// Lets the player open without internet, and plays songs saved with "Save songs offline".
const SHELL = 'shell-v1', SONGS = 'songs-v1';
const SHELL_FILES = ['./', 'index.html', 'tracks.json', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(SHELL).then(c => c.addAll(SHELL_FILES).catch(() => {})).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => ![SHELL, SONGS].includes(k)).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// Answer a "Range" request (how browsers stream audio) from a song saved whole.
async function rangeFrom(cached, range) {
  const blob = await cached.blob(), size = blob.size;
  const m = /bytes=(\d*)-(\d*)/.exec(range || '');
  let start = m && m[1] ? +m[1] : 0, end = m && m[2] ? +m[2] : size - 1;
  if (m && !m[1] && m[2]) { start = Math.max(0, size - +m[2]); end = size - 1; }
  if (start >= size) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${size}` } });
  end = Math.min(end, size - 1);
  return new Response(blob.slice(start, end + 1), { status: 206, headers: {
    'Content-Type': cached.headers.get('Content-Type') || 'audio/mpeg', 'Content-Range': `bytes ${start}-${end}/${size}`,
    'Content-Length': String(end - start + 1), 'Accept-Ranges': 'bytes' } });
}

self.addEventListener('fetch', e => {
  const req = e.request, u = new URL(req.url);
  if (req.method !== 'GET' || u.origin !== location.origin) return;
  const path = u.pathname.toLowerCase();
  const isMedia = req.destination === 'audio' || req.destination === 'video' || /\.(mp3|m4a|aac|wav|ogg|oga|opus|flac|mp4|m4v|webm|mov)$/.test(path);

  if (isMedia) {
    e.respondWith((async () => {
      const cached = await caches.match(u.href, { ignoreSearch: true, ignoreVary: true });
      if (cached) return req.headers.get('range') ? rangeFrom(cached, req.headers.get('range')) : cached;
      return fetch(req);                                      // not saved: stream from the internet as usual
    })());
    return;
  }
  // The page, playlist and lyrics: fresh when online, saved copy when offline.
  if (req.mode === 'navigate' || /\.(html|json|lrc|txt|webmanifest)$/.test(path) || path.endsWith('/')) {
    e.respondWith((async () => {
      try {
        const r = await fetch(req, { cache: 'no-cache' });
        if (r.ok) { const c = await caches.open(SHELL); c.put(req, r.clone()); }
        return r;
      } catch {
        return (await caches.match(req, { ignoreSearch: true })) || (req.mode === 'navigate' ? caches.match('index.html') : Response.error());
      }
    })());
    return;
  }
  // Pictures and icons: saved copy first.
  e.respondWith(caches.match(req).then(r => r || fetch(req).then(res => {
    if (res.ok && req.destination === 'image') caches.open(SHELL).then(c => c.put(req, res.clone()));
    return res;
  })));
});
