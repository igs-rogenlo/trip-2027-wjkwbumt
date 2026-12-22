'use strict';
const root=self.registration.scope;
const build='06ecf4230ead11cf6f23',digest='0d51d8286b9f2785ceede3b3a7393e2b732c23bf7094a80017360782a932461f';
const cacheName='journal:'+new URL(root).pathname+build;
const previous='ph-trip-2027-v1';
async function valid(res){
  if(!res||!res.ok||res.redirected||!res.headers.get('content-type')?.includes('text/html'))return false;
  const body=await res.clone().arrayBuffer();
  const hash=new Uint8Array(await crypto.subtle.digest('SHA-256',body));
  return Array.from(hash,x=>x.toString(16).padStart(2,'0')).join('')===digest;
}
self.addEventListener('install',event=>event.waitUntil((async()=>{
  const page=await fetch(root+'?build='+build,{cache:'no-store',credentials:'omit',redirect:'error'});
  if(!await valid(page))throw Error('Unexpected build');
  const cache=await caches.open(cacheName);
  await cache.put(root,page);
  await self.skipWaiting();
})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{
  const mine='journal:'+new URL(root).pathname;
  for(const k of await caches.keys())if(k===previous||(k.startsWith(mine)&&k!==cacheName))await caches.delete(k);
  await self.clients.claim();
})()));
self.addEventListener('message',event=>{
  if(event.data!=='journal:offline'||!event.ports[0])return;
  event.waitUntil((async()=>{
    const cache=await caches.open(cacheName);
    const saved=await cache.match(root);
    event.ports[0].postMessage(await valid(saved)?build:null);
  })());
});
self.addEventListener('fetch',event=>{
  const req=event.request;
  if(req.method!=='GET'||req.mode!=='navigate')return;
  const url=new URL(req.url);url.search='';url.hash='';
  if(url.href!==root&&url.href!==root+'index.html')return;
  event.respondWith((async()=>{
    const cache=await caches.open(cacheName);
    const stored=await cache.match(root);
    const ctl=new AbortController(),timer=setTimeout(()=>ctl.abort(),3200);
    try{
      const fresh=await fetch(req,{signal:ctl.signal,cache:'no-cache'});
      if(await valid(fresh)){
        if(!stored)await cache.put(root,fresh.clone()).catch(()=>{});
        return fresh;
      }
      if(fresh.ok&&!fresh.redirected&&fresh.headers.get('content-type')?.includes('text/html')
        &&(await fresh.clone().text()).includes('name="locked-journal"'))return fresh;
    }catch{}finally{clearTimeout(timer)}
    if(await valid(stored))return stored;
    try{const again=await fetch(req,{cache:'no-cache'});if(again.ok)return again}catch{}
    return new Response('離線版未就緒，請連網再次開啟或使用備用 PDF。',{status:503,headers:{'Content-Type':'text/plain;charset=utf-8'}});
  })());
});
