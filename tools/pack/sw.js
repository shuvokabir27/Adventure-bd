/* Keeps the game on the phone: new files come from the net when there is one, and from here when there is none. */
const NAME='kuakata-124',OWN=['./'].concat('@FILES@'.split(' '));
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(NAME).then(c=>Promise.all(OWN.map(u=>c.add(u).catch(()=>{})))))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n!==NAME&&n.startsWith(NAME.split('-')[0])).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||/^\/(admin|shop|api|ok|privacy|delete-account)(\/|$)|\/kuakata\/bd\/(?!kalapara|index)/.test(new URL(r.url).pathname))return;const own=new URL(r.url).origin===location.origin,keep=q=>{if(q&&(q.status===200||q.type==='opaque')){const c=q.clone();caches.open(NAME).then(s=>s.put(r,c)).catch(()=>{})}return q};
 e.respondWith(own?fetch(r).then(keep).catch(()=>caches.match(r,{ignoreSearch:true})):caches.match(r).then(m=>m||fetch(r).then(keep)))});
