const C="manutec-v8",SH=["./","./index.html","./motorista.html","./manutec.html","./config.js","./manifest.webmanifest","./icon-192.png","./icon-512.png"];
self.addEventListener("install",e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>Promise.all(SH.map(u=>c.add(u).catch(()=>{})))))});
self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>clients.claim())));
self.addEventListener("fetch",e=>{const r=e.request;if(r.method!=="GET")return;const u=new URL(r.url);if(u.origin!==location.origin)return;
e.respondWith(Promise.race([fetch(r).then(x=>{if(x&&x.ok){const c=x.clone();caches.open(C).then(h=>h.put(r,c))}return x}),new Promise((_,j)=>setTimeout(j,4000))]).catch(()=>caches.match(r).then(m=>m||(r.mode==="navigate"?caches.match("./motorista.html"):undefined)).then(m=>m||new Response("Sem conexão",{status:503}))))});
