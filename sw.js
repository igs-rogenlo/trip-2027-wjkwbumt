const root=self.registration.scope,key='ph-trip-2027-v1';
async function save(cache,res){
 if(res.ok&&!res.redirected&&res.headers.get('Content-Type')?.includes('text/html')&&(await res.clone().text()).includes('id="pick"')&&(await res.clone().text()).includes('id="desk"'))await cache.put(root,res.clone());
}
self.addEventListener('install',e=>e.waitUntil((async()=>{
 const c=await caches.open(key);
 await save(c,await fetch(root,{cache:'reload'}));
 if(!await c.match(root))throw Error('Trip page not ready');
 await self.skipWaiting()
})()));
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
 const u=new URL(e.request.url);u.search='';u.hash='';
 if(e.request.method!=='GET'||e.request.mode!=='navigate'||![root,root+'index.html'].includes(u.href))return;
 e.respondWith((async()=>{
 const c=await caches.open(key),ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),5500);
 try{const res=await fetch(e.request,{cache:'no-cache',signal:ctrl.signal});if(!res.ok)return await c.match(root)||res;
 await save(c,res).catch(()=>{});return res}
 catch{return await c.match(root)||Response.error()}finally{clearTimeout(timer)}
 })())
});
