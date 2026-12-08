/* 앱 설치용 최소 서비스 워커 — 캐시하지 않고 항상 최신 사이트를 불러온다 */
self.addEventListener('install', function(){ self.skipWaiting(); });
self.addEventListener('activate', function(e){ e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', function(){ /* 네트워크 그대로 사용 */ });
