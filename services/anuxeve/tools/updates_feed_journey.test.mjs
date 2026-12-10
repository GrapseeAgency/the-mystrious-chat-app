import assert from 'node:assert/strict';
import { randomUUID, createHash } from 'node:crypto';
import { performance } from 'node:perf_hooks';
import { test } from 'node:test';
import { deflateSync } from 'node:zlib';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const lab = new URL(process.env.ANUXEVE_UPDATES_HTTP_LAB ?? 'http://invalid');
const labKey = process.env.ANUXEVE_UPDATES_HTTP_LAB_KEY;
if (lab.protocol !== 'http:' || lab.hostname !== '127.0.0.1' || !lab.port ||
    lab.username || lab.password || lab.pathname !== '/' || lab.search || lab.hash ||
    !/^[a-f0-9]{48}$/.test(labKey ?? '')) {
  throw new Error('Run only with the disposable loopback Anuxeve Go fixture.');
}

const root = '/api/v2/updates';
const receipts = [];
const timings = new Map();
const uuid = () => randomUUID().replaceAll('-', '');
const encode = value => encodeURIComponent(value);
const link = (route, query) => route + '?' + new URLSearchParams(query);
const rowIDs = page => page.items.map(item => item.id);

async function request(method, path, { actor, body, expected = 200, fixture = false, group = 'other', extraHeaders = {} } = {}) {
  const target = new URL(path, lab);
  assert.equal(target.origin, lab.origin, 'prohibit non-lab endpoints');
  const headers = { Accept: 'application/json', ...extraHeaders };
  if (fixture) headers['X-Updates-Lab'] = labKey;
  if (actor) headers.Authorization = 'Bearer ' + actor.token;
  if (body !== undefined && !headers['Content-Type']) headers['Content-Type'] = 'application/json';
  const begin = performance.now();
  const res = await fetch(target, {
    method, headers, body: body === undefined || Buffer.isBuffer(body) ? body : JSON.stringify(body),
    signal: AbortSignal.timeout(7000), redirect: 'error',
  });
  const elapsed = performance.now() - begin;
  const text = await res.text();
  assert.equal(res.status, expected, method + ' ' + target.pathname + ': ' + text.slice(0, 700));
  if (actor && expected < 300 && !fixture) assert.match(res.headers.get('cache-control') ?? '', /no-store/);
  if (expected === 200) {
    if (!timings.has(group)) timings.set(group, []);
    timings.get(group).push(elapsed);
  }
  return text ? JSON.parse(text) : undefined;
}

function call(actor, method, suffix, body, expected = 200, group) {
  return request(method, root + suffix, { actor, body, expected, group });
}

async function account(name,privateAccount=false) {
  const actor = await request('POST', '/__updates_lab/accounts/demo_' + name + (privateAccount?'?private=1':''), { expected: 201, fixture: true });
  assert.equal(actor.id, 'demo_' + name);
  assert.match(actor.token, /^[a-f0-9]{64}$/);
  return actor;
}

async function publish(actor, body, fields = {}) {
  const payload = { clientId: uuid(), audience: 'public', body, ...fields };
  const receipt = await call(actor, 'POST', '/posts', payload, 201);
  assert.equal(receipt.replayed, false);
  assert.match(receipt.id, /^[a-f0-9]{36}$/);
  receipts.push({ actor, id: receipt.id });
  return { id: receipt.id, payload };
}

async function feed(actor, mode, query = {}) {
  const page = await call(actor, 'GET', link('/feed', { mode, ...query }), undefined, 200, mode);
  assert.equal(page.viewerId, actor.id, 'feed continuation and anchored pages bind to this account');
  return page;
}

async function scroll(actor, mode) {
  const seen = new Set();
  const pages = [];
  let next = {};
  const ranked = mode === 'for-you';
  for (let i = 0; i < 12; i++) {
    const page = await feed(actor, mode, next);
    assert.equal(page.mode, mode);
    assert.ok(page.items.length <= 30);
    for (const item of page.items) {
      assert.ok(!seen.has(item.id), 'cursor returned the same post twice');
      seen.add(item.id);
    }
    pages.push(page);
    if (ranked ? page.nextAfter == null : page.nextBefore == null) return { pages, seen };
    if (ranked) {
      assert.equal(page.snapshot, pages[0].snapshot);
      assert.ok(Number(page.nextAfter) > Number(next.after ?? 0));
      next = { snapshot: page.snapshot, after: page.nextAfter };
    } else {
      assert.match(page.nextBefore, /^\d+$/);
      if (next.before) assert.ok(BigInt(page.nextBefore) < BigInt(next.before));
      next = { before: page.nextBefore };
    }
  }
  assert.fail('the feed cursor did not finish after twelve pages');
}

function pngFixture() {
  function chunk(name, data) {
    const typeAndData = Buffer.concat([Buffer.from(name), data]);
    let crc = 0xffffffff;
    for (const b of typeAndData) {
      crc ^= b;
      for (let i = 0; i < 8; i++) crc = (crc >>> 1) ^ (crc & 1 ? 0xedb88320 : 0);
    }
    const length = Buffer.alloc(4);
    const checksum = Buffer.alloc(4);
    length.writeUInt32BE(data.length);
    checksum.writeUInt32BE((crc ^ 0xffffffff) >>> 0);
    return Buffer.concat([length, typeAndData, checksum]);
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(8, 0);
  ihdr.writeUInt32BE(4, 4);
  ihdr[8] = 8;
  ihdr[9] = 2;
  const rows = Buffer.alloc(4 * (1 + 8 * 3));
  for (let i = 0; i < rows.length; i++) {
    if (i % 25) rows[i] = i;
  }
  return Buffer.concat([Buffer.from('89504e470d0a1a0a', 'hex'), chunk('IHDR', ihdr),
    chunk('IDAT', deflateSync(rows)), chunk('IEND', Buffer.alloc(0))]);
}

const action = (actor, id, signal, enabled = true) =>
  call(actor, 'PUT', '/posts/' + encode(id) + '/signals/' + signal, { enabled }, 204);

test('Anuxeve social and ranking journey on a disposable backend', { timeout: 70000 }, async t => {
  const [viewer, outsider, ...authors] = await Promise.all(
    ['viewer', 'outsider', 'camera', 'books', 'sports', 'music', 'travel', 'art'].map(name=>account(name)),
  );
  const [camera, books] = authors;
  const topics = ['photography', 'books', 'sports', 'music', 'travel', 'art-design'];
  const inventory = [];
  let restricted;
  try {
    await t.test('authentication, publication receipts, follows and privacy', async () => {
      await request('GET', root + '/feed?mode=for-you', { expected: 401 });
      for (const author of authors) {
        await call(viewer, 'PUT', '/following/' + author.id, { enabled: true }, 204);
      }
      for (let i = 0; i < authors.length; i++) {
        for (let n = 0; n < 6; n++) {
          const item = await publish(authors[i], topics[i] + ' demo subject ' + String(n + 1), { topics: [topics[i]], language: 'en' });
          inventory.push(item.id);
          if (i === 0 && n === 0) {
            const retry = await call(authors[i], 'POST', '/posts', item.payload);
            assert.deepEqual(retry, { id: item.id, replayed: true });
            await call(authors[i], 'POST', '/posts', { ...item.payload, body: 'different intent' }, 409);
          }
        }
      }
      restricted = await publish(camera, 'connections only fixture', { audience: 'connections' });
      await call(outsider, 'GET', '/posts/' + restricted.id, undefined, 404);
      await call(viewer, 'GET', '/posts/' + restricted.id, undefined, 404);
      await call(viewer, 'PUT', '/interests', { topics: ['photography'] }, 204);
      await call(viewer, 'PUT', '/preferences', { languages: ['en'], learnFromActivity: false });
    });

    await t.test('publication recovery can check a lost acknowledgement without publishing or disclosing a post', async()=>{
      const owner=await account('send_journal'),key=randomUUID(),route='/publication-receipts/'+key;
      const expected=state=>({viewerId:owner.id,clientId:key,state});
      assert.deepEqual(await call(owner,'GET',route),expected('notObserved'));
      const payload={clientId:key,audience:'public',kind:'post',body:'This is not part of a recovery response.'};
      const confirmation=await call(owner,'POST','/posts?receipt=1',payload,201);
      assert.deepEqual(confirmation,{viewerId:owner.id,clientId:key,id:confirmation.id,replayed:false});
      receipts.push({actor:owner,id:confirmation.id});
      assert.deepEqual(await call(owner,'GET',route),expected('committed'));
      assert.deepEqual(await call(outsider,'GET',route),{viewerId:outsider.id,clientId:key,state:'notObserved'});
      const outsiderCancel={viewerId:outsider.id,clientId:key,state:'cancelled'};
      assert.deepEqual(await call(outsider,'PUT',route+'/cancel'),outsiderCancel);
      assert.deepEqual(await call(outsider,'PUT',route+'/cancel'),outsiderCancel);
      await call(outsider,'POST','/posts?receipt=1',payload,409);
      await call(outsider,'POST','/posts',payload,409); // even a pre-receipt client cannot insert the cancelled identity
      assert.deepEqual(await call(owner,'PUT',route+'/cancel'),expected('committed'));
      assert.deepEqual(await call(owner,'POST','/posts?receipt=1',payload),{...confirmation,replayed:true});
      await call(owner,'DELETE','/posts/'+confirmation.id,undefined,204);
      assert.deepEqual(await call(owner,'GET',route),expected('committed'));
      assert.deepEqual(await call(owner,'PUT',route+'/cancel'),expected('committed'));
      await call(outsider,'GET','/posts/'+confirmation.id,undefined,404);
      const racingKey=randomUUID(),raceRoute='/publication-receipts/'+racingKey;
      const [attempt,decision]=await Promise.all([
        fetch(new URL(root+'/posts?receipt=1',lab),{method:'POST',headers:{Authorization:'Bearer '+owner.token,'Content-Type':'application/json'},
          body:JSON.stringify({...payload,clientId:racingKey}),redirect:'error',signal:AbortSignal.timeout(7000)}),
        call(owner,'PUT',raceRoute+'/cancel')
      ]);
      assert.ok(['committed','cancelled'].includes(decision.state));assert.equal(decision.viewerId,owner.id);assert.equal(decision.clientId,racingKey);
      const attemptBody=await attempt.json();
      if(decision.state==='committed'){assert.equal(attempt.status,201);assert.equal(attemptBody.clientId,racingKey);receipts.push({actor:owner,id:attemptBody.id});}
      else{assert.equal(attempt.status,409);await call(owner,'POST','/posts?receipt=1',{...payload,clientId:racingKey},409);}
      assert.deepEqual(await call(owner,'GET',raceRoute),decision);
    });

    await t.test('following from a post binds original and reposter, replays only the same result, and never grants audience access',async()=>{
      const reader=await account('follow_reader'),peer=await account('follow_other'),writer=await account('follow_writer'),sharer=await account('follow_sharer');
      const original=await publish(writer,'A public original'),privatePost=await publish(writer,'Private to connections',{audience:'connections'});
      const repost=await publish(sharer,'',{kind:'repost',originalId:original.id});
      const actPath=(author,post,role)=>link('/following/'+author.id,{post,role});
      const path=actPath(writer,repost.id,'author'),sharePath=actPath(sharer,repost.id,'reposter');
      const write=(who,url,expected,enabled,status=200)=>call(who,'PUT',url+'&review=1',{expected,enabled},status);
      const card=await call(reader,'GET',path),prior=card.review;assert.equal(card.author.id,writer.id);
      assert.deepEqual(prior,{viewerId:reader.id,authorId:writer.id,postId:repost.id,role:'author',relationship:'following',enabled:false,revision:0});
      assert.equal((await call(reader,'GET',sharePath)).author.id,sharer.id);
      await call(reader,'GET',actPath(sharer,repost.id,'author'),undefined,404);
      await call(reader,'GET',actPath(writer,original.id,'reposter'),undefined,404);
      await write(peer,path,prior,true,409);await write(reader,sharePath,prior,true,409);await write(reader,path,{...prior,revision:null},true,400);
      const snap=await feed(reader,'for-you'),changed=await write(reader,path,prior,true);
      assert.equal(changed.outcome,'changed');assert.deepEqual(changed.review,{...prior,enabled:true,revision:1});
      await call(reader,'GET',link('/feed',{mode:'for-you',snapshot:snap.snapshot,after:0}),undefined,404);
      assert.deepEqual(await write(reader,path,prior,true),{review:changed.review,outcome:'alreadyCurrent'}); // no second follow or generation
      assert.deepEqual(rowIDs(await feed(reader,'following')),[original.id]);await call(reader,'GET','/posts/'+privatePost.id,undefined,404);
      let fromSharer=(await call(reader,'GET',sharePath)).review;
      await write(reader,sharePath,fromSharer,true);
      assert.deepEqual(new Set(rowIDs(await feed(reader,'following'))),new Set([original.id,repost.id]));
      await write(reader,path,changed.review,false,409); // different reviewed graph generation
      let current=(await call(reader,'GET',path)).review;
      const cleared=await write(reader,path,current,false);assert.equal(cleared.review.enabled,false);
      await write(reader,path,prior,true,409); // a delayed earlier enable cannot undo a newer unfollow
      assert.deepEqual(rowIDs(await feed(reader,'following')),[repost.id]);
      await call(reader,'PUT','/following/'+writer.id,{enabled:true},204); // legacy writes invalidate a stale review
      await write(reader,path,cleared.review,false,409);
      current=(await call(reader,'GET',path)).review;
      await call(reader,'PUT','/mutes/'+writer.id,{enabled:true},204);
      await call(reader,'GET',path,undefined,404);await write(reader,path,current,false,404);assert.deepEqual((await feed(reader,'following')).items,[]);
      await call(reader,'PUT','/mutes/'+writer.id,{enabled:false},204);
      current=(await call(reader,'GET',path)).review;await request('POST','/api/v2/blocks/'+writer.id,{actor:reader,expected:200});
      await write(reader,path,current,false,404);await request('DELETE','/api/v2/blocks/'+writer.id,{actor:reader,expected:200});
      fromSharer=(await call(reader,'GET',sharePath)).review;
      await call(sharer,'PUT','/posts/'+repost.id+'/restrict',undefined,204);
      await write(reader,sharePath,fromSharer,false,404);await call(reader,'GET',sharePath,undefined,404);
      assert.equal((await call(reader,'GET','/following')).items.some(i=>i.authorId===sharer.id),true);
      assert.deepEqual((await call(peer,'GET','/following')).items,[]);
    });

    await t.test('owner-only following and muted lists paginate consistently and can remove withheld accounts without exposing them',async()=>{
      const reader=await account('manage_reader'),peer=await account('manage_peer'),authors=[];
      for(let batch=0;batch<51;batch+=5){
        const names=Array.from({length:Math.min(5,51-batch)},(_,i)=>'manage_a'+String(i+batch).padStart(2,'0'));
        authors.push(...await Promise.all(names.map(n=>account(n))));
      }
      for(const a of authors)await call(reader,'PUT','/following/'+a.id,{enabled:true},204);
      const list=(actor,kind,after,revision)=>call(actor,'GET',link('/'+kind,{receipt:1,...(after?{after,revision}:{})}));
      const remove=(actor,kind,entry,from,status=200,extra={})=>call(actor,'PUT','/'+kind+'/'+entry.authorId+'?manage=1',{
        expected:{viewerId:from.viewerId,authorId:entry.authorId,relationship:from.relationship,revision:from.revision},enabled:false,...extra},status);
      const first=await list(reader,'following'),second=await list(reader,'following',first.nextAfter,first.revision);
      assert.equal(first.viewerId,reader.id);assert.equal(first.relationship,'following');assert.equal(first.items.length,50);
      assert.equal(first.nextAfter,first.items.at(-1).authorId);assert.equal(second.items.length,1);assert.equal(second.requestedAfter,first.nextAfter);
      assert.deepEqual([...first.items,...second.items].map(e=>e.authorId),authors.map(a=>a.id).sort());
      assert.equal(second.nextAfter,null);assert.equal(second.revision,first.revision);
      await call(reader,'GET',link('/following',{receipt:1,after:first.nextAfter}),undefined,400);
      const target=authors[0];await request('POST','/api/v2/blocks/'+target.id,{actor:reader,expected:200});
      const hiddenPage=await list(reader,'following'),withheld=hiddenPage.items.find(e=>e.authorId===target.id);
      assert.deepEqual(withheld,{authorId:target.id,profile:null});
      await remove(peer,'following',withheld,hiddenPage,409);await remove(reader,'following',withheld,hiddenPage,400,{enabled:true});
      const removed=await remove(reader,'following',withheld,hiddenPage);assert.deepEqual(removed,{
        viewerId:reader.id,authorId:target.id,relationship:'following',enabled:false,revision:hiddenPage.revision+1,outcome:'removed'});
      assert.equal((await remove(reader,'following',withheld,hiddenPage)).outcome,'notPresent');
      await call(reader,'GET',link('/following',{receipt:1,after:first.nextAfter,revision:first.revision}),undefined,404);
      assert.ok(!(await list(reader,'following')).items.some(e=>e.authorId===target.id));assert.deepEqual((await list(peer,'following')).items,[]);
      await request('DELETE','/api/v2/blocks/'+target.id,{actor:reader,expected:200});
      await call(reader,'PUT','/following/'+target.id,{enabled:true},204);
      await remove(reader,'following',withheld,hiddenPage,409); // a delayed unfollow must not undo a new follow
      await call(reader,'PUT','/mutes/'+target.id,{enabled:true},204);
      const muted=await list(reader,'mutes');assert.equal(muted.relationship,'mute');assert.equal(muted.items.length,1);
      await remove(reader,'following',muted.items[0],muted,409);
      await request('POST','/api/v2/blocks/'+target.id,{actor:reader,expected:200});
      const masked=await list(reader,'mutes');assert.equal(masked.items[0].profile,null);
      assert.equal((await remove(reader,'mutes',masked.items[0],masked)).outcome,'removed');
      assert.deepEqual((await list(reader,'mutes')).items,[]);
      const stillStored=(await list(reader,'following')).items.find(e=>e.authorId===target.id);assert.equal(stillStored.profile,null);
      await call(reader,'PUT','/following/'+target.id,{enabled:true},404); // unmuting does not remove the block
      await request('DELETE','/api/v2/blocks/'+target.id,{actor:reader,expected:200});
    });

    await t.test('public search binds its window, rechecks the exact result, and cannot match withdrawn text or expose private originals',async()=>{
      const reader=await account('search_reader'), other=await account('search_peer'), writer=await account('search_writer');
      const search=(who,payload,status=200)=>call(who,'POST','/search/review',payload,status);
      const index=()=>request('POST','/__updates_lab/refresh-index',{expected:204,fixture:true});
      const base={query:'demo subject',requestId:randomUUID()};
      await request('POST',root+'/search/review',{body:base,expected:401});
      const hidden=await publish(writer,'lapis iris hidden',{audience:'connections'});
      const subject=await publish(writer,'lapis iris note');
      const quote=await publish(writer,'lapis iris quotation',{kind:'quote',originalId:subject.id});
      const multilingual=await publish(writer,'bosque frío de invierno');
      const priv=await account('search_private',true);const privateNote=await publish(priv,'lapis iris private profile');
      await index();
      const a=await search(reader,base);
      assert.equal(a.viewerId,reader.id);assert.equal(a.requestId,base.requestId);assert.equal(a.requestedCursor,'');assert.equal(a.openId,'');
      assert.equal(a.items.length,30);assert.match(a.next,/^s1\.[0-9]+\.[0-9]+\.[0-9]+\.[0-9a-f]{64}$/);
      assert.ok(!a.next.includes(base.query) && !a.next.includes(reader.id));
      const b=await search(reader,{...base,cursor:a.next});assert.equal(b.requestedCursor,a.next);assert.equal(b.next,null);
      assert.deepEqual(new Set([...a.items,...b.items].map(x=>x.id)),new Set(inventory));
      const after=await publish(writer,'demo subject newly published');await index();
      assert.ok(!(await search(reader,{...base,cursor:a.next})).items.some(x=>x.id===after.id));
      await search(other,{...base,cursor:a.next},409);await search(reader,{...base,query:'different',cursor:a.next},409);
      await search(reader,{...base,requestId:randomUUID(),cursor:a.next},409);
      await search(reader,{...base,cursor:a.next.slice(0,-1)+(a.next.endsWith('f')?'0':'f')},409);
      await search(reader,{...base,openId:subject.id,cursor:a.next},400);
      await search(reader,{...base,query:'a\u0000b'},400);await search(reader,{...base,query:'x'},400);
      assert.deepEqual((await search(reader,{...base,query:'-absent'})).items,[]);
      const spanish=await search(reader,{query:'frío invierno',requestId:randomUUID()});assert.deepEqual(rowIDs(spanish),[multilingual.id]);
      const find={query:'lapis iris',requestId:randomUUID()};
      const ids=page=>new Set(page.items.map(x=>x.id));
      assert.deepEqual(ids(await search(reader,find)),new Set([subject.id,quote.id]));
      for(const id of [hidden.id,privateNote.id])await search(reader,{...find,openId:id},404);
      assert.deepEqual(ids(await search(reader,{...find,openId:subject.id})),new Set([subject.id]));
      await call(reader,'PUT','/mutes/'+writer.id,{enabled:true},204);
      await search(reader,{...find,openId:subject.id},404);assert.deepEqual((await search(reader,find)).items,[]);
      await call(reader,'PUT','/mutes/'+writer.id,{enabled:false},204);
      await action(reader,subject.id,'hide');await search(reader,{...find,openId:subject.id},404);await action(reader,subject.id,'hide',false);
      await call(writer,'PUT','/posts/'+subject.id+'/text',{expectedRevision:0,body:'new caption no earlier terms'});
      await search(reader,{...find,openId:subject.id},404);
      assert.deepEqual(ids(await call(reader,'GET','/search?q=lapis%20iris')),new Set([quote.id]));
      await index();assert.equal((await search(reader,{...find,query:'earlier terms',openId:subject.id})).items[0].body,'new caption no earlier terms');
      await call(writer,'PUT','/posts/'+subject.id+'/restrict',undefined,204);
      const ownQuote=(await search(writer,{...find,openId:quote.id})).items[0];
      assert.equal(ownQuote.original,null);assert.equal(ownQuote.originalUnavailable,true);
      await request('POST','/api/v2/blocks/'+writer.id,{actor:reader,expected:200});
      await search(reader,{...find,openId:quote.id},404);
    });

    await t.test('authors label only the draft or publication they chose; feed preferences and other accounts stay unchanged',async()=>{
      const writer=await account('post_labels'),peer=await account('other_labels');
      await request('GET',root+'/topics?receipt=1',{expected:401});
      const [controls,interests]=await Promise.all([call(writer,'GET','/preferences?receipt=1'),call(writer,'GET','/interests?receipt=1')]);
      const catalog=await call(writer,'GET','/topics?receipt=1');
      assert.deepEqual(Object.keys(catalog).sort(),['catalog','viewerId']);
      assert.equal(catalog.viewerId,writer.id);assert.deepEqual(catalog.catalog,await call(writer,'GET','/topics'));
      assert.equal((await call(peer,'GET','/topics?receipt=1')).viewerId,peer.id);
      const ids=catalog.catalog.map(x=>x.id);assert.ok(ids.length>=6 && new Set(ids).size===ids.length);
      const own={body:'Author-selected language; not a viewer preference.',audience:'connections',language:'pt-br',topics:ids.slice(0,5),media:[]};
      const draft=await call(writer,'PUT','/draft',{expectedRevision:0,draft:own});assert.deepEqual(draft.draft,own);
      const restored=await call(writer,'GET','/draft');assert.deepEqual(restored.draft,own);
      assert.equal((await call(peer,'GET','/draft')).draft,null);
      await call(writer,'PUT','/draft',{expectedRevision:restored.revision,draft:{...own,topics:ids.slice(0,6)}},400);
      await call(writer,'PUT','/draft',{expectedRevision:restored.revision,draft:{...own,language:'bad tag'}},400);
      assert.deepEqual(await call(writer,'GET','/draft'),restored);
      const post=await publish(writer,own.body,{...own,draftRevision:restored.revision});
      const view=await call(writer,'GET','/posts/'+post.id);assert.equal(view.language,'pt-br');assert.deepEqual(view.topics,[...own.topics].sort());
      await call(peer,'GET','/posts/'+post.id,undefined,404);
      assert.equal((await call(writer,'GET','/draft')).draft,null);
      assert.deepEqual(await call(writer,'GET','/interests?receipt=1'),interests);
      assert.deepEqual(await call(writer,'GET','/preferences?receipt=1'),controls);
    });
    await t.test('interest choices are owner-bound, reviewed together with the catalog and safe across concurrent editors',async()=>{
      const actor=await account('review_topics'),peer=await account('other_topics'),route='/interests?receipt=1';
      const {catalog,review:first}=await call(actor,'GET',route),other=(await call(peer,'GET',route)).review;
      assert.equal(first.viewerId,actor.id);assert.equal(first.revision,0);assert.deepEqual(first.topics,[]);
      assert.ok(catalog.some(t=>t.id==='science' && t.label));assert.equal(new Set(catalog.map(t=>t.id)).size,catalog.length);
      await call(peer,'PUT',route,{expected:first,topics:['books']},409);
      await call(actor,'PUT',route,{topics:['science']},400);
      await call(actor,'PUT',route,{expected:first,topics:['science','science']},400);
      await call(actor,'PUT',route,{expected:first,topics:['not-in-the-catalog']},409);
      const attempts=await Promise.all([['books','science'],['photography']].map(topics=>fetch(new URL(root+route,lab),{
        method:'PUT',headers:{Authorization:'Bearer '+actor.token,'Content-Type':'application/json'},body:JSON.stringify({expected:first,topics}),
        redirect:'error',signal:AbortSignal.timeout(7000)})));
      assert.deepEqual(attempts.map(r=>r.status).sort(),[200,409]);
      const won=await attempts.find(r=>r.status===200).json();assert.equal(won.viewerId,actor.id);assert.equal(won.revision,first.revision+1);
      assert.deepEqual(won.topics,attempts[0].status===200?['books','science']:['photography']);
      assert.deepEqual((await call(actor,'GET',route)).review,won);
      assert.deepEqual(await call(actor,'PUT',route,{expected:won,topics:won.topics}),won); // no-op leaves ranking snapshots valid
      const snap=await feed(actor,'for-you');
      const cleared=await call(actor,'PUT',route,{expected:won,topics:[]});assert.equal(cleared.revision,won.revision+1);
      await call(actor,'GET',link('/feed',{mode:'for-you',snapshot:snap.snapshot,after:0}),undefined,404);
      await call(actor,'PUT',route,{expected:first,topics:['travel']},409); // original visible choices returned, revision did not
      assert.deepEqual(await call(actor,'GET','/interests'),[]);assert.deepEqual((await call(peer,'GET',route)).review,other);
      await call(actor,'PUT','/interests',{topics:['books']},204); // legacy writes still invalidate reviewed clients
      await call(actor,'PUT',route,{expected:cleared,topics:['music']},409);
      assert.deepEqual((await call(actor,'GET',route)).review.topics,['books']);
    });

    await t.test('reviewed ranking controls reject stale consent and keep explicit saves private through reset',async()=>{
      const who=await account('review_controls'),other=await account('other_controls'),route='/preferences?receipt=1';
      const initial=await call(who,'GET',route),otherInitial=await call(other,'GET',route);
      assert.equal(initial.viewerId,who.id);assert.equal(initial.learnFromActivity,true);assert.equal(initial.recordFeedImpressions,false);assert.equal(initial.sharePublicFollowsForDiscovery,false);
      const edit=(expected,overrides)=>({expected,languages:expected.languages,learnFromActivity:expected.learnFromActivity,
        recordFeedImpressions:expected.recordFeedImpressions,sharePublicFollowsForDiscovery:expected.sharePublicFollowsForDiscovery,...overrides});
      const options=edit(initial,{languages:['pt-br','fr','ar'],recordFeedImpressions:true,sharePublicFollowsForDiscovery:initial.canSharePublicFollows});
      await call(other,'PUT',route,options,409);
      const privateViewer=await account('private_controls',true),privateReview=await call(privateViewer,'GET',route);
      assert.equal(privateReview.canSharePublicFollows,false);
      await call(privateViewer,'PUT',route,edit(privateReview,{sharePublicFollowsForDiscovery:true}),409);
      assert.deepEqual(await call(privateViewer,'GET',route),privateReview);
      const enableProof=await call(who,'PUT',route,options),enabled=enableProof.preferences;
      assert.equal(enableProof.resetApplied,false);assert.ok(enabled.revision>initial.revision);
      assert.equal(enabled.recordFeedImpressions,true);assert.deepEqual(enabled.languages,['ar','fr','pt-br']);
      await action(who,inventory[0],'save');await action(who,inventory[0],'nod');
      const snap=await feed(who,'for-you');
      const noMeasure=(await call(who,'PUT',route,edit(enabled,{recordFeedImpressions:false}))).preferences;
      assert.ok(noMeasure.revision>enabled.revision);
      await call(who,'GET',link('/feed',{mode:'for-you',snapshot:snap.snapshot,after:0}),undefined,404);
      const measuredAgain=(await call(who,'PUT',route,edit(noMeasure,{recordFeedImpressions:true}))).preferences;
      assert.equal(measuredAgain.recordFeedImpressions,enabled.recordFeedImpressions);
      await call(who,'PUT',route,edit(enabled,{languages:['de']}),409); // ABA: same choices, different consent revision
      const disabling=edit(measuredAgain,{learnFromActivity:false,recordFeedImpressions:false,sharePublicFollowsForDiscovery:false,resetLearning:true});
      const resetProof=await call(who,'PUT',route,disabling),disabled=resetProof.preferences;
      assert.equal(resetProof.resetApplied,true);assert.ok(disabled.revision>enabled.revision);
      await call(who,'PUT',route,disabling,409); // a lost acknowledgement cannot reset a later window again
      assert.equal(disabled.recordFeedImpressions,false);assert.equal(disabled.learnFromActivity,false);assert.equal(disabled.sharePublicFollowsForDiscovery,false);
      await call(who,'PUT',route,edit(enabled,{languages:['en']}),409);
      await call(who,'PUT',route,edit(disabled,{recordFeedImpressions:true}),400);
      assert.deepEqual(await call(who,'GET',route),disabled);
      assert.deepEqual(await call(other,'GET',route),otherInitial);
      const saved=await feed(who,'saved');assert.ok(saved.items.some(p=>p.id===inventory[0] && p.saved && p.nodded));
    });

    await t.test('private saved collection pages, returns to its anchor, and rechecks removal and access', async()=>{
      const reader=await account('saved_reader');
      assert.deepEqual((await feed(reader,'saved')).items,[]);
      for(const id of inventory.slice(0,32)) await action(reader,id,'save');
      const {pages,seen}=await scroll(reader,'saved');
      assert.equal(seen.size,32);assert.ok(pages.length>1);
      assert.ok(pages.every(p=>p.items.every(i=>i.saved===true)));
      const anchor=pages[1].items[0].id;
      assert.deepEqual((await feed(outsider,'saved')).items,[]);
      await call(outsider,'GET',link('/feed',{mode:'saved',anchor}),undefined,404);
      let page=await feed(reader,'saved',{anchor});
      assert.equal(page.items[page.anchorIndex].id,anchor);
      await action(reader,anchor,'save',false);
      await call(reader,'GET',link('/feed',{mode:'saved',anchor}),undefined,404);
      await action(reader,anchor,'save');page=await feed(reader,'saved',{anchor});
      assert.equal(page.items[page.anchorIndex].id,anchor);
      const withdrawing=await publish(books,'Saved only until eligibility changes');
      await action(reader,withdrawing.id,'save');
      await call(books,'PUT','/posts/'+withdrawing.id+'/restrict',undefined,204);
      await call(reader,'GET',link('/feed',{mode:'saved',anchor:withdrawing.id}),undefined,404);
      assert.ok(!rowIDs(await feed(reader,'saved')).includes(withdrawing.id));
    });

    await t.test('a removed Following head never gets resurrected; active readers can return around another eligible post',async()=>{
      const who=await account('window_reader'),writer=await account('window_writer'),other=await account('window_bystander');
      await call(who,'PUT','/following/'+writer.id,{enabled:true},204);
      const batch=[];for(let i=0;i<7;i++)batch.push(await publish(writer,'continuation fixture '+i));
      const old=await feed(who,'following'),head=old.items[0].id,visible=old.items[3].id,neighbor=old.items[4].id;
      assert.equal((await call(who,'GET',link('/feed/freshness',{head}))).count,0);
      await call(writer,'PUT','/posts/'+head+'/restrict',undefined,204);
      await call(who,'GET',link('/feed/freshness',{head}),undefined,404);
      const kept=await feed(who,'following',{anchor:visible});assert.equal(kept.items[kept.anchorIndex].id,visible);assert.ok(!rowIDs(kept).includes(head));
      await call(writer,'PUT','/posts/'+visible+'/restrict',undefined,204);
      await call(who,'GET',link('/feed',{mode:'following',anchor:visible}),undefined,404);
      const adjacent=await feed(who,'following',{anchor:neighbor});assert.equal(adjacent.items[adjacent.anchorIndex].id,neighbor);
      assert.ok(adjacent.items.every(x=>x.id!==head && x.id!==visible));
      await call(other,'GET',link('/feed',{mode:'following',anchor:neighbor}),undefined,404);
      await call(who,'PUT','/mutes/'+writer.id,{enabled:true},204);
      await call(who,'GET',link('/feed',{mode:'following',anchor:neighbor}),undefined,404);
      const fresh=await feed(who,'following');assert.deepEqual(fresh.items,[]);
    });

    await t.test('scroll Following chronologically, then resume at the exact post', async () => {
      const { pages, seen } = await scroll(viewer, 'following');
      assert.ok(pages.length > 1);
      assert.equal(seen.size, inventory.length);
      assert.equal(seen.has(restricted.id), false);
      assert.equal(pages[0].items[0].id, inventory.at(-1));
      const anchor = pages[0].items[12].id;
      const resumed = await feed(viewer, 'following', { anchor });
      assert.equal(resumed.items[resumed.anchorIndex].id, anchor);
      assert.ok(resumed.anchorIndex <= 10);
      const mute = (enabled) => call(viewer,'PUT','/mutes/'+books.id+'?receipt=1',{enabled});
      for (const enabled of [true,true,false]) {
        assert.deepEqual(await mute(enabled),{viewerId:viewer.id,authorId:books.id,relationship:'mute',enabled});
        if (enabled) assert.ok(!(await feed(viewer,'following')).items.some(p=>p.author.id===books.id));
      }
      const visibleHead = pages[0].items[0].id;
      const waiting = h => call(viewer, 'GET', link('/feed/freshness', { head: h }));
      assert.deepEqual(await waiting(visibleHead), { viewerId: viewer.id, head: visibleHead, count: 0, hasMore: false });
      await publish(camera, 'Restricted while reading', { audience: 'connections' });
      assert.equal((await waiting(visibleHead)).count, 0);
      const fresh = await publish(camera, 'An eligible new post while reading');
      assert.equal((await waiting(visibleHead)).count, 1);
      assert.equal(pages[0].items[0].id, visibleHead);
      assert.equal((await feed(viewer, 'following')).items[0].id, fresh.id);
      assert.ok(!rowIDs(resumed).includes(restricted.id));
    });

    await t.test('walk a fixed ranked snapshot, fence it to its owner, and verify audience withdrawal', async () => {
      const { pages, seen } = await scroll(viewer, 'for-you');
      const first = pages[0];
      assert.ok(seen.size >= 31);
      assert.ok(pages.length > 1);
      assert.ok(!seen.has(restricted.id));
      assert.ok(typeof first.rankVersion === 'string');
      const chosen = first.items[Math.min(first.items.length - 1, 8)];
      const anchor = await feed(viewer, 'for-you', { snapshot: first.snapshot, anchor: chosen.id });
      assert.equal(anchor.items[anchor.anchorIndex].id, chosen.id);
      await call(outsider, 'GET', link('/feed', { mode: 'for-you', snapshot: first.snapshot, after: 0 }), undefined, 404);
      const creator = receipts.find(receipt => receipt.id === chosen.id)?.actor;
      assert.ok(creator, 'ranked post must have a real fixture publication receipt');
      assert.equal(creator.id, chosen.author.id, 'ranked attribution must match its actual publisher');
      await call(creator, 'PUT', '/posts/' + chosen.id + '/restrict', undefined, 204);
      const replay = await feed(viewer, 'for-you', { snapshot: first.snapshot, after: 0 });
      assert.equal(rowIDs(replay).includes(chosen.id), false);
      await call(viewer, 'GET', link('/feed', { mode: 'for-you', snapshot: first.snapshot, anchor: chosen.id }), undefined, 404);
    });

    await t.test('new viewer, private actions, report and optimistic edit', async () => {
      const cold = await feed(outsider, 'for-you');
      assert.ok(cold.items.length > 0);
      assert.equal(rowIDs(cold).includes(restricted.id), false);
      const post = await publish(books, 'editable author message');
      const nodProof = await call(viewer, 'PUT', '/posts/' + post.id + '/signals/nod?receipt=1', { enabled: true });
      assert.deepEqual(nodProof, {viewerId: viewer.id, postId: post.id, signal: 'nod', enabled: true});
      await action(viewer, post.id, 'nod'); // legacy callers still receive 204
      await action(viewer, post.id, 'save');
      const seenByOther = await call(outsider, 'GET', '/posts/' + post.id);
      assert.equal(seenByOther.nodded, false);
      assert.equal(seenByOther.saved, false);
      const saved = await feed(viewer, 'saved');
      assert.ok(rowIDs(saved).includes(post.id));
      await call(outsider, 'PUT', '/posts/' + post.id + '/text', { expectedRevision: 0, body: 'not owner' }, 404);
      const edited = await call(books, 'PUT', '/posts/' + post.id + '/text', { expectedRevision: 0, body: 'updated author message' });
      assert.equal(edited.revision, 1);
      await call(books, 'PUT', '/posts/' + post.id + '/text', { expectedRevision: 0, body: 'stale editor' }, 409);
      for (const signal of ['hide', 'not-interested']) {
        for (const enabled of [true,false]) {
          const p=await call(viewer,'PUT','/posts/'+post.id+'/signals/'+signal+'?receipt=1',{enabled});
          assert.deepEqual(p,{viewerId:viewer.id,postId:post.id,signal,enabled});
          assert.equal(rowIDs(await feed(viewer,'following')).includes(post.id),!enabled);
        }
      }
      const report = { reason: 'other', details: 'disposable reviewer fixture' };
      const sent = await call(viewer, 'POST', '/posts/' + post.id + '/report?receipt=1', report, 202);
      assert.deepEqual(sent,{viewerId:viewer.id,postId:post.id,received:true});
      assert.deepEqual(await call(viewer,'POST','/posts/'+post.id+'/report?receipt=1',report,202),sent);
      await call(viewer, 'POST', '/posts/' + post.id + '/report', report, 202);
      await call(viewer, 'POST', '/posts/' + post.id + '/report', report, 202);
      const receipt = await call(viewer, 'GET', '/posts/' + post.id + '/report');
      assert.equal(receipt.status, 'received');
      await call(outsider, 'GET', '/posts/' + post.id + '/report', undefined, 404);
      await call(books, 'PUT', '/posts/' + post.id + '/text', { expectedRevision: 1, body: 'pending report' }, 409);
      await action(viewer, post.id, 'save', false);
    });

    await t.test('a reporter can privately find retained receipts without reopening a withdrawn post or reply',async()=>{
      const [reporter,writer,stranger]=await Promise.all(['receipt_history','receipt_writer','receipt_peer'].map(n=>account(n)));
      const history=(who,body={})=>call(who,'POST','/reports/history',body);
      await request('POST',root+'/reports/history',{body:{},expected:401});
      assert.deepEqual(await history(reporter),{viewerId:reporter.id,requestedCursor:'',requestedAfter:'',items:[],next:null});
      const p=await publish(writer,'withdrawn report subject'),parent=await publish(writer,'discussion subject');
      const child=await publish(stranger,'withdrawn report reply',{kind:'reply',parentId:parent.id});
      const reason={reason:'other',details:'private reporter statement not for history'};
      await call(reporter,'POST','/posts/'+p.id+'/report?receipt=1',reason,202);
      await call(reporter,'POST','/posts/'+parent.id+'/discussion/'+child.id+'/report?receipt=1',reason,202);
      await call(reporter,'POST','/posts/'+p.id+'/report?receipt=1',reason,202);
      await call(writer,'DELETE','/posts/'+p.id,undefined,204);
      await call(writer,'PUT','/posts/'+parent.id+'/restrict',{audience:'connections'},204);
      await call(reporter,'GET','/posts/'+p.id,undefined,404);
      await call(reporter,'GET','/posts/'+child.id,undefined,404);
      const page=await history(reporter);assert.equal(page.viewerId,reporter.id);assert.equal(page.next,null);
      assert.deepEqual(new Set(page.items.map(r=>r.postId)),new Set([p.id,child.id]));
      for(const row of page.items){
        assert.deepEqual(Object.keys(row).sort(),['postId','reviewedAt','status','submittedAt']);
        assert.equal(row.status,'received');assert.equal(row.reviewedAt,null);assert.ok(Number.isFinite(Date.parse(row.submittedAt)));
        const exact=await call(reporter,'GET','/posts/'+row.postId+'/report');
        assert.equal(exact.postId,row.postId);assert.equal(exact.status,row.status);assert.equal(Date.parse(exact.submittedAt),Date.parse(row.submittedAt));
      }
      assert.deepEqual((await history(stranger)).items,[]);assert.deepEqual((await history(writer)).items,[]);
      await call(reporter,'POST','/reports/history',{afterPostId:p.id},400);
      await call(stranger,'POST','/reports/history',{owner:reporter.id},400);
    });

    await t.test('rising public categories require five visible authors, use actual tags, and recheck a withdrawn open',async()=>{
      const [reader,other,hidden,...writers]=await Promise.all([account('rising_reader'),account('rising_peer'),account('rising_private',true),
        ...['one','two','three','four','five'].map(n=>account('rising_'+n))]);
      const review=(who,p,want=200)=>call(who,'POST','/trends/review',p,want);
      const seed={requestId:randomUUID(),language:'sw-ke'},choice={...seed,topic:'science'};
      await request('POST',root+'/trends/review',{body:seed,expected:401});
      const ids=[],bodies=['Buds opening on the north-facing stalk.','Five stones cooled at different rates.','The moon crossed the edge of the frame.','A shadow shifted across the dial.','Light split into narrow colored bands.'];
      for(let i=0;i<4;i++)ids.push((await publish(writers[i],bodies[i],{topics:['science'],language:i%2?'sw-tz':'sw'})).id);
      const privateRow=await publish(hidden,'A separate private-account entry.',{topics:['science'],language:'sw'});
      const connections=await publish(writers[4],'Only my connections should see this.',{topics:['science'],language:'sw',audience:'connections'});
      const untagged=await publish(writers[0],'science appears in this caption but the category is different.',{topics:['books'],language:'sw'});
      assert.deepEqual((await review(reader,seed)).topics,[]);await review(reader,choice,404);
      const last=await publish(writers[4],bodies[4],{topics:['science'],language:'sw'});ids.push(last.id);
      const listed=await review(reader,seed);assert.equal(listed.viewerId,reader.id);assert.equal(listed.requestId,seed.requestId);
      assert.deepEqual(listed.topics,[{topic:'science',label:'Science'}]);assert.deepEqual(listed.items,[]);assert.equal(listed.next,null);
      assert.deepEqual(await call(other,'GET','/trends?language=sw-ke'),listed.topics);
      const posts=await review(reader,choice);assert.deepEqual(posts.topics,listed.topics);assert.equal(posts.topic,'science');
      assert.deepEqual(new Set(posts.items.map(p=>p.id)),new Set(ids));
      for(const p of posts.items){assert.equal(p.audience,'public');assert.equal(p.kind,'post');assert.ok(p.topics.includes('science'));assert.equal(p.language.split('-')[0],'sw');}
      assert.ok(!posts.items.some(p=>[privateRow.id,connections.id,untagged.id].includes(p.id)));
      const detail=await review(reader,{...choice,openId:last.id});assert.deepEqual(rowIDs(detail),[last.id]);assert.equal(detail.next,null);
      await review(reader,{...choice,openId:untagged.id},404);
      assert.deepEqual((await review(other,{requestId:randomUUID(),language:'ga'})).topics,[]);
      await call(writers[4],'PUT','/posts/'+last.id+'/restrict',undefined,204);
      await review(reader,{...choice,openId:last.id},404);assert.deepEqual((await review(reader,seed)).topics,[]);
      await review(other,{...seed,language:'invalid tag'},400);await review(other,{...seed,openId:last.id},400);
    });

    await t.test('a privately saved reply reopens its exact current conversation without granting a hidden parent',async()=>{
      const [reader,writer,replier,peer]=await Promise.all(['saved_thread','saved_parent','saved_child','saved_peer'].map(n=>account(n)));
      const rootPost=await publish(writer,'The discussion context.'),other=await publish(writer,'A different thread.');
      const child=await publish(replier,'The exact reply I want to keep.',{kind:'reply',parentId:rootPost.id});
      const path=(r=rootPost.id,c=child.id)=>'/posts/'+r+'/discussion/'+c+'/saved';
      const saved=async(who,want)=>assert.deepEqual(await call(who,'PUT',path(),{enabled:want}),{viewerId:who.id,rootId:rootPost.id,replyId:child.id,saved:want});
      await request('GET',root+path(),{expected:401});await call(reader,'GET',path(),undefined,404);
      await call(reader,'PUT',path(),{},400);await call(reader,'PUT',path(other.id),{enabled:true},404);
      await saved(reader,true);await saved(reader,true);await saved(peer,true);
      const library=await feed(reader,'saved');const stored=library.items.find(p=>p.id===child.id);
      assert.equal(stored.kind,'reply');assert.equal(stored.parentId,rootPost.id);assert.equal(stored.saved,true);
      const focus=await call(reader,'GET',path());
      assert.deepEqual(Object.keys(focus).sort(),['parent','reply','replyId','rootId','viewerId']);
      assert.equal(focus.viewerId,reader.id);assert.equal(focus.parent.id,rootPost.id);assert.equal(focus.reply.id,child.id);
      assert.equal(focus.reply.saved,true);assert.equal(focus.reply.parentId,rootPost.id);assert.equal(focus.reply.body,'The exact reply I want to keep.');
      await call(reader,'GET',path(other.id),undefined,404);await call(replier,'GET',path(),undefined,404);
      await call(reader,'PUT','/mutes/'+writer.id,{enabled:true},204);
      assert.ok((await feed(reader,'saved')).items.some(p=>p.id===child.id),'private bookmark itself did not disappear');
      await call(reader,'GET',path(),undefined,404);await call(reader,'PUT',path(),{enabled:true},404);
      assert.equal((await call(peer,'GET',path())).reply.id,child.id);
      await saved(reader,false);assert.ok(!(await feed(reader,'saved')).items.some(p=>p.id===child.id));
      await call(reader,'PUT','/mutes/'+writer.id,{enabled:false},204);await saved(reader,true);
      await call(writer,'PUT','/posts/'+rootPost.id+'/restrict',undefined,204);
      await call(reader,'GET',path(),undefined,404);await call(peer,'GET',path(),undefined,404);
      await saved(reader,false);await call(reader,'PUT',path(),{enabled:true},404);
      await call(reader,'PUT',path(other.id),{enabled:false},404);
    });

    await t.test('a followed comment opens its exact original or quote thread, never a different or withdrawn reply',async()=>{
      const [reader,only,peer,author,reposter,followed,other] = await Promise.all(
        ['hint_reader','hint_open_only','hint_peer','hint_author','hint_reposter','hint_followed','hint_other'].map(n=>account(n)));
      const relate=(who,person,value)=>call(who,'PUT','/following/'+person.id,{enabled:value},204);
      for(const acct of [author,reposter,followed])await relate(reader,acct,true);
      await relate(only,followed,true);await relate(only,reposter,true);await relate(peer,reposter,true);
      const parent=await publish(author,'The original conversation.'),unrelated=await publish(author,'Another conversation.');
      const repost=await publish(reposter,'',{kind:'repost',originalId:parent.id});
      const quote=await publish(reposter,'Words introducing a separate discussion.',{kind:'quote',originalId:parent.id});
      const media=await request('POST',root+'/media?receipt=1',{actor:followed,body:pngFixture(),expected:201,
        extraHeaders:{'Content-Type':'image/png','Idempotency-Key':uuid()}});
      const text='葉'.repeat(241)+' the full response.';
      const old=await publish(followed,text,{kind:'reply',parentId:parent.id,media:[{id:media.id,description:'Leaf detail'}]});
      await publish(other,'Newer but the reader does not follow me.',{kind:'reply',parentId:parent.id});
      const onQuote=await publish(followed,'This reply belongs to the quote, not its source.',{kind:'reply',parentId:quote.id});
      const read=(v,c,reply,surface='following',status=200,snapshot)=>call(v,'GET',link('/posts/'+c+'/followed-replies/'+reply,{surface,...(snapshot?{snapshot}:{})}),undefined,status);
      const rows=async()=>new Map((await feed(reader,'following')).items.map(x=>[x.id,x]));
      const shown=await rows();
      for(const id of [parent.id,repost.id]){
        const h=shown.get(id).followedReply;assert.equal(h.rootId,parent.id);assert.equal(h.id,old.id);assert.equal(h.authorId,followed.id);
        assert.equal(h.hasMoreText,true);assert.equal([...h.body].length,240);assert.equal(h.mediaCount,1);
      }
      assert.equal(shown.get(quote.id).followedReply.id,onQuote.id);assert.equal(shown.get(quote.id).followedReply.rootId,quote.id);
      assert.equal(shown.get(unrelated.id).followedReply,null);
      await request('GET',root+'/posts/'+repost.id+'/followed-replies/'+old.id+'?surface=following',{expected:401});
      await read(reader,repost.id,old.id,'other',400);await read(reader,repost.id,old.id,'for-you',400);
      await read(reader,repost.id,old.id,'following',400,'irrelevant');await read(peer,repost.id,old.id,'following',404);
      await read(reader,repost.id,onQuote.id,'following',404);await read(reader,quote.id,old.id,'following',404);
      await read(reader,unrelated.id,old.id,'following',404);await read(reader,repost.id,old.id,'saved',404);
      const ranked=await feed(reader,'for-you');const selected=ranked.items.find(r=>[parent.id,repost.id,quote.id].includes(r.id) && r.followedReply);assert.ok(selected,'eligible followed comment expected in this synthetic ranked fixture');
      const hit=await read(reader,selected.id,selected.followedReply.id,'for-you',200,ranked.snapshot);assert.equal(hit.snapshot,ranked.snapshot);assert.equal(hit.surface,'for-you');
      await read(only,selected.id,selected.followedReply.id,'for-you',404,ranked.snapshot);
      const newer=await publish(followed,'A newer reply appeared after the preview.',{kind:'reply',parentId:parent.id});
      assert.equal((await rows()).get(repost.id).followedReply.id,newer.id);
      const exact=await read(only,repost.id,old.id);
      assert.deepEqual([exact.viewerId,exact.carrierId,exact.rootId,exact.authorId,exact.replyId,exact.surface],[only.id,repost.id,parent.id,followed.id,old.id,'following']);
      assert.equal(exact.snapshot,null);assert.equal(exact.parent.id,parent.id);assert.equal(exact.reply.parentId,parent.id);assert.equal(exact.reply.body,text);assert.equal(exact.reply.media[0].id,media.id);
      assert.equal((await read(reader,quote.id,onQuote.id)).parent.id,quote.id);
      await relate(reader,reposter,false);await read(reader,repost.id,old.id,'following',404);await relate(reader,reposter,true);
      await read(reader,selected.id,selected.followedReply.id,'for-you',404,ranked.snapshot); // relationship revision invalidated the old window
      await action(reader,repost.id,'save');assert.equal((await read(reader,repost.id,old.id,'saved')).surface,'saved');
      await call(reader,'PUT','/mutes/'+author.id,{enabled:true},204);
      assert.equal((await feed(reader,'saved')).items.find(i=>i.id===repost.id).followedReply,null);await read(reader,repost.id,old.id,'saved',404);
      await call(reader,'PUT','/mutes/'+author.id,{enabled:false},204);
      await relate(reader,followed,false);assert.equal((await rows()).get(repost.id).followedReply,null);await read(reader,repost.id,old.id,'following',404);
      await relate(reader,followed,true);await action(reader,old.id,'hide');await read(reader,repost.id,old.id,'following',404);
      await action(reader,repost.id,'save',false);await read(reader,repost.id,newer.id,'saved',404);
      await call(author,'PUT','/posts/'+parent.id+'/restrict',{audience:'connections'},204);
      await read(only,repost.id,old.id,'following',404);assert.equal((await read(reader,quote.id,onQuote.id)).replyId,onQuote.id);
    });

    await t.test('author controls bind to the exact owner and post; deleting a repost preserves its original', async () => {
      const owned=await publish(books,'First caption');
      const path='/posts/'+owned.id,editor=path+'/text?editor=1';
      await call(viewer,'GET',editor,undefined,404);
      assert.deepEqual(await call(books,'GET',editor),{viewerId:books.id,postId:owned.id,body:'First caption',revision:0,media:[]});
      const changed=await call(books,'PUT',editor,{expectedRevision:0,body:'  Edited caption  '});
      assert.deepEqual(changed,{viewerId:books.id,postId:owned.id,body:'Edited caption',revision:1,media:[]});
      await call(books,'PUT',editor,{expectedRevision:0,body:'stale'},409);
      assert.deepEqual(await call(books,'PUT',editor,{expectedRevision:1,body:'Edited caption'}),changed);
      const repost=await publish(camera,'',{kind:'repost',originalId:owned.id});
      await call(camera,'GET','/posts/'+repost.id+'/text?editor=1',undefined,404);
      await call(books,'DELETE','/posts/'+repost.id+'?receipt=1',undefined,404);
      const receipt={viewerId:camera.id,postId:repost.id,action:'delete'};
      assert.deepEqual(await call(camera,'DELETE','/posts/'+repost.id+'?receipt=1'),receipt);
      assert.deepEqual(await call(camera,'DELETE','/posts/'+repost.id+'?receipt=1'),receipt);
      assert.equal((await call(viewer,'GET',path)).body,'Edited caption');
      await call(viewer,'PUT',path+'/restrict?receipt=1',undefined,404);
      assert.deepEqual(await call(books,'PUT',path+'/restrict?receipt=1'),{viewerId:books.id,postId:owned.id,action:'restrict'});
      await call(outsider,'GET',path,undefined,404);
      await call(books,'DELETE',path,undefined,204);
      await call(books,'GET',editor,undefined,404);
    });

    await t.test('reset one viewer without disturbing another viewer or chronological Following', async () => {
      const first = await feed(viewer, 'for-you');
      const other = await feed(outsider, 'for-you');
      const before = await feed(viewer, 'following');
      const result = await call(viewer, 'PUT', '/preferences', {
        languages: ['en'], learnFromActivity: false, resetLearning: true, recordFeedImpressions: true,
      });
      assert.equal(result.learnFromActivity, false);
      assert.equal(result.recordFeedImpressions, false);
      await call(viewer, 'GET', link('/feed', { mode: 'for-you', snapshot: first.snapshot, after: 0 }), undefined, 404);
      const stillThere = await feed(outsider, 'for-you', { snapshot: other.snapshot, after: 0 });
      assert.deepEqual(rowIDs(stillThere), rowIDs(other));
      const after = await feed(viewer, 'for-you');
      assert.notEqual(after.snapshot, first.snapshot);
      assert.equal(after.impressionClaims, undefined);
      assert.deepEqual(rowIDs(await feed(viewer, 'following')), rowIDs(before));
    });

    await t.test('review and clear one private draft revision without clearing a newer copy, local media or a published update',async()=>{
      const owner=await account('draft_clear_owner'),peer=await account('draft_clear_other');
      const current=who=>call(who,'GET','/draft');
      const write=(who,expectedRevision,draft,status=200)=>call(who,'PUT','/draft',{expectedRevision,draft},status);
      const clear=(who,expectedRevision,status=200)=>call(who,'POST','/draft/clear',{expectedRevision},status);
      const payload=body=>({body,audience:'connections',language:'en',media:[],topics:[]});
      assert.deepEqual(await current(owner),{viewerId:owner.id,revision:0,draft:null,unavailableMediaIds:[]});
      await request('POST',root+'/draft/clear',{body:{expectedRevision:1},expected:401});
      await clear(owner,0,400);await clear(owner,1,409);
      await call(owner,'POST','/draft/clear',{},400);
      const other=await write(peer,0,payload('Another account’s copy.'));
      const bytes=pngFixture();
      const stage=await request('POST',root+'/media?receipt=1',{actor:owner,body:bytes,expected:201,
        extraHeaders:{'Content-Type':'image/png','Idempotency-Key':uuid()}});
      const art=[{id:stage.id,description:'My unpublished photo.'}];
      const first=await write(owner,0,{...payload('Initial private copy.'),media:art});
      assert.equal(first.revision,1);
      // Omission (including an unknown nested field) is not an instruction to erase.
      await call(owner,'PUT','/draft',{expectedRevision:first.revision},400);
      await write(owner,first.revision,{...payload('bad'),extra:1},400);
      await call(peer,'POST','/draft/clear',{viewerId:owner.id,expectedRevision:first.revision},400);
      assert.deepEqual(await current(owner),first);assert.deepEqual(await current(peer),other);
      const second=await write(owner,first.revision,{...payload('Edited from the other device.'),media:art});
      await clear(owner,first.revision,409);assert.deepEqual(await current(owner),second);
      const proof={viewerId:owner.id,reviewedRevision:second.revision,revision:second.revision+1,state:'absent'};
      const acks=await Promise.all([clear(owner,second.revision),clear(owner,second.revision)]);
      assert.deepEqual(acks,[proof,proof]);assert.deepEqual(await current(owner),{viewerId:owner.id,revision:proof.revision,draft:null,unavailableMediaIds:[]});
      assert.deepEqual(await current(peer),other);
      const oldKey=randomUUID();
      await call(owner,'POST','/posts',{clientId:oldKey,body:'Stale revision',audience:'public',kind:'post',draftRevision:second.revision},409);
      assert.equal((await call(owner,'GET','/publication-receipts/'+oldKey)).state,'notObserved');
      const replacement=await write(owner,proof.revision,payload('This saved version belongs to tomorrow.'));
      await clear(owner,second.revision,409);assert.deepEqual(await current(owner),replacement);
      // Staged bytes survive removing the saved pointer: publication is a separate explicit action.
      const fromEditor=await publish(owner,'The author kept editing after removing the saved copy.',{media:art});
      const original=await call(owner,'GET','/posts/'+fromEditor.id);
      assert.equal(original.media[0].id,stage.id);assert.equal(original.media[0].description,art[0].description);
      assert.deepEqual(await current(owner),replacement);
      const ordinary=await publish(owner,replacement.draft.body,{audience:'connections',draftRevision:replacement.revision});
      assert.deepEqual(await clear(owner,replacement.revision),{viewerId:owner.id,reviewedRevision:replacement.revision,revision:replacement.revision+1,state:'absent'});
      assert.equal((await call(owner,'GET','/posts/'+ordinary.id)).body,replacement.draft.body);
      assert.deepEqual(await current(peer),other);
      // Existing explicit-null writers still work; omitting the field is what is rejected.
      assert.equal((await write(peer,other.revision,null)).draft,null);
    });

    await t.test('stage a photo, save and publish its draft, then edit and withdraw the attachment', async () => {
      const bytes = pngFixture();
      const upload = { actor: camera, body: bytes, expected: 201,
        extraHeaders: { 'Content-Type': 'image/png', 'Idempotency-Key': uuid() } };
      const media = await request('POST', root + '/media?receipt=1', upload);
      assert.equal(media.viewerId,camera.id);assert.equal(media.mime,'image/png');
      assert.equal(media.clientId,upload.extraHeaders['Idempotency-Key']);
      assert.equal(media.inputSha256,createHash('sha256').update(bytes).digest('hex'));
      const replay = await request('POST', root + '/media?receipt=1', { ...upload, expected: 200 });
      assert.deepEqual(replay,{...media,replayed:true});
      assert.equal(replay.id, media.id);
      assert.equal(replay.replayed, true);
      assert.deepEqual((await call(viewer, 'POST', '/media/metadata', { mediaIds: [media.id] })).items, []);
      const staged = await call(camera, 'POST', '/media/metadata', { mediaIds: [media.id, uuid()] });
      assert.equal(staged.items.length, 1);
      assert.deepEqual([staged.items[0].width, staged.items[0].height, staged.items[0].dimensionsOf], [8, 4, 'image']);
      const draft = await call(camera, 'PUT', '/draft', {
        expectedRevision: 0, draft: { body: 'Photo with an editable description', audience: 'public',
          media: [{ id: media.id, description: 'First description' }] },
      });
      assert.equal(draft.revision, 1);
      assert.equal(draft.viewerId,camera.id);
      await call(camera,'PUT','/draft',{expectedRevision:0,draft:{body:'must not overwrite',audience:'public'}},409);
      const otherDraft=await call(viewer,'GET','/draft');
      assert.equal(otherDraft.viewerId,viewer.id);assert.equal(otherDraft.draft,null);
      const restored = await call(camera, 'GET', '/draft');
      assert.equal(restored.viewerId,camera.id);
      assert.equal(restored.draft.body,'Photo with an editable description');
      assert.equal(restored.draft.media[0].id, media.id);
      assert.deepEqual(restored.unavailableMediaIds, []);
      const post = await publish(camera, restored.draft.body, {
        draftRevision: restored.revision, media: restored.draft.media,
      });
      const cleared = await call(camera, 'GET', '/draft');
      assert.equal(cleared.draft, null);
      const head = await fetch(new URL(root + '/media/' + media.id, lab), {
        method: 'HEAD', headers: { Authorization: 'Bearer ' + viewer.token }, signal: AbortSignal.timeout(7000),
      });
      assert.equal(head.status, 200);
      assert.equal(head.headers.get('X-Anuxeve-Update-Media'), media.id);
      assert.equal(head.headers.get('X-Anuxeve-Update-Viewer'), viewer.id);
      assert.equal(head.headers.get('X-Anuxeve-Update-Variant'), 'original');
      assert.equal(Number(head.headers.get('content-length')), staged.items[0].byteLength);
      assert.equal(await head.text(), '');
      const altSearch={query:'first description',requestId:randomUUID(),openId:post.id};
      await request('POST','/__updates_lab/refresh-index',{expected:204,fixture:true});
      assert.equal((await call(viewer,'POST','/search/review',altSearch)).items[0].id,post.id);
      const edited = await call(camera, 'PUT', '/posts/' + post.id + '/text', {
        expectedRevision: 0, mediaDescriptions: [{ id: media.id, description: 'Accessible photo description' }],
      });
      assert.equal(edited.revision, 1);
      await call(viewer,'POST','/search/review',altSearch,404);
      await request('POST','/__updates_lab/refresh-index',{expected:204,fixture:true});
      assert.equal((await call(viewer,'POST','/search/review',{...altSearch,query:'accessible photo'})).items[0].id,post.id);
      assert.equal((await call(viewer, 'GET', '/posts/' + post.id)).media[0].description, 'Accessible photo description');
      const editor='/posts/'+post.id+'/text?editor=1';
      const state=await call(camera,'GET',editor);
      assert.deepEqual(state.media,[{id:media.id,description:'Accessible photo description'}]);
      const final=await call(camera,'PUT',editor,{expectedRevision:state.revision,mediaDescriptions:[{id:media.id,description:'Revised accessible description'}]});
      assert.equal(final.revision,state.revision+1); assert.deepEqual(final.media,[{id:media.id,description:'Revised accessible description'}]);
      await call(camera, 'PUT', '/posts/' + post.id + '/restrict', undefined, 204);
      assert.deepEqual((await call(viewer, 'POST', '/media/metadata', { mediaIds: [media.id] })).items, []);
      await call(viewer, 'HEAD', '/media/' + media.id, undefined, 404);
    });

    await t.test('open the exact quoted original with full text and media, preserving feed versus Saved eligibility',async()=>{
      const author=await account('quote_author'),writer=await account('quote_writer'),reader=await account('quote_reader');
      const bytes=pngFixture(),media=await request('POST',root+'/media?receipt=1',{actor:author,body:bytes,expected:201,
        extraHeaders:{'Content-Type':'image/png','Idempotency-Key':uuid()}});
      const body='🪶'.repeat(405)+' The ending must be readable from the quote.';
      const subject=await publish(author,body,{media:[{id:media.id,description:'The original feather.'}]});
      const unused=await publish(author,'Unrelated independent update.');
      const q=await publish(writer,'My own comment.',{kind:'quote',originalId:subject.id});
      const q2=await publish(writer,'Other wrapper.',{kind:'quote',originalId:unused.id});
      const attached=(await call(reader,'GET','/posts/'+q.id)).original;
      assert.equal(attached.truncated,true);assert.equal([...attached.body].length,400);assert.deepEqual(attached.media,[]);
      const open=(actor,quote,original,surface,expected=200)=>call(actor,'GET','/posts/'+quote+'/quoted-original/'+original+'?surface='+surface,undefined,expected);
      await request('GET',root+'/posts/'+q.id+'/quoted-original/'+subject.id+'?surface=feed',{expected:401});
      await open(reader,q.id,subject.id,'unsupported',400);
      for(const pair of [[q.id,unused.id],[q2.id,subject.id],[subject.id,subject.id],[subject.id,q.id]]){
        await open(reader,...pair,'feed',404);
      }
      const full=await open(reader,q.id,subject.id,'feed');
      assert.deepEqual(Object.keys(full).sort(),['originalId','quoteId','source','surface','viewerId']);
      assert.equal(full.viewerId,reader.id);assert.equal(full.quoteId,q.id);assert.equal(full.originalId,subject.id);assert.equal(full.surface,'feed');
      assert.equal(full.source.body,body);assert.equal(full.source.kind,'post');assert.equal(full.source.author.id,author.id);
      assert.equal(full.source.media.length,1);assert.equal(full.source.media[0].id,media.id);assert.equal(full.source.media[0].description,'The original feather.');
      assert.deepEqual(Object.keys(full.source).sort(),['audience','author','body','createdAt','id','kind','media']);
      await open(reader,q.id,subject.id,'saved',404);
      await action(reader,q.id,'save');assert.equal((await open(reader,q.id,subject.id,'saved')).surface,'saved');
      await open(writer,q.id,subject.id,'saved',404);
      await action(reader,subject.id,'hide');await open(reader,q.id,subject.id,'feed',404);
      assert.equal((await open(reader,q.id,subject.id,'saved')).source.id,subject.id);
      await action(reader,q.id,'save',false);await open(reader,q.id,subject.id,'saved',404);
      await action(reader,subject.id,'hide',false);
      await call(reader,'PUT','/mutes/'+writer.id,{enabled:true},204);await open(reader,q.id,subject.id,'feed',404);
      await call(reader,'PUT','/mutes/'+writer.id,{enabled:false},204);
      await call(author,'PUT','/posts/'+subject.id+'/text',{expectedRevision:0,body:'Edited original.',mediaDescriptions:[{id:media.id,description:'Updated description.'}]});
      const edited=await open(reader,q.id,subject.id,'feed');assert.equal(edited.source.body,'Edited original.');
      assert.equal(edited.source.media[0].description,'Updated description.');assert.equal((await call(reader,'GET','/posts/'+q.id)).original.truncated,false);
      await action(reader,q.id,'save');await call(writer,'PUT','/posts/'+q2.id+'/restrict',undefined,204);
      await open(reader,q2.id,unused.id,'feed',404);
      await request('POST','/api/v2/blocks/'+author.id,{actor:reader,expected:200});
      await open(reader,q.id,subject.id,'feed',404);await open(reader,q.id,subject.id,'saved',404);
      await request('DELETE','/api/v2/blocks/'+author.id,{actor:reader,expected:200});
      await call(author,'PUT','/posts/'+subject.id+'/restrict',undefined,204);
      await open(reader,q.id,subject.id,'feed',404);await open(reader,q.id,subject.id,'saved',404);
      const revoked=(await feed(reader,'saved')).items.find(x=>x.id===q.id);
      assert.ok(revoked);assert.equal(revoked.original,null);assert.equal(revoked.originalUnavailable,true);
      const mediaHead=await fetch(new URL(root+'/media/'+media.id,lab),{method:'HEAD',headers:{Authorization:'Bearer '+reader.token},redirect:'error'});
      assert.equal(mediaHead.status,404);
    });
    await t.test('explicit playback reads the current original; a withdrawn movie cannot renew', async () => {
      const folder = mkdtempSync(join(tmpdir(),'updates-movie-fixture-'));
      try {
        const file=join(folder,'sample.mp4');
        execFileSync('ffmpeg',['-hide_banner','-loglevel','error','-nostdin','-f','lavfi','-i','color=c=navy:s=96x64:r=12',
          '-t','1','-an','-threads','1','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',file],{timeout:8000});
        const media=await request('POST',root+'/media',{actor:camera,body:readFileSync(file),expected:201,
          extraHeaders:{'Content-Type':'video/mp4','Idempotency-Key':uuid()}});
        const post=await publish(camera,'A sandbox movie',{media:[{id:media.id,description:'Solid blue clip'}]});
        for (const [variant,type] of [['original','video/mp4'],['poster','image/jpeg']]) {
          const address=new URL(root+'/media/'+media.id+(variant==='poster'?'?variant=poster':''),lab);
          const read = method => fetch(address,{method,headers:{Authorization:'Bearer '+viewer.token},redirect:'error',signal:AbortSignal.timeout(7000)});
          const head=await read('HEAD'),loaded=await read('GET');
          for(const response of [head,loaded]){
            assert.equal(response.status,200);
            assert.equal(response.headers.get('content-type'),type);
            assert.equal(response.headers.get('X-Anuxeve-Update-Media'),media.id);
            assert.equal(response.headers.get('X-Anuxeve-Update-Viewer'),viewer.id);
            assert.equal(response.headers.get('X-Anuxeve-Update-Variant'),variant);
          }
          assert.ok(Number(head.headers.get('content-length'))>0);
          assert.equal((await loaded.arrayBuffer()).byteLength,Number(head.headers.get('content-length')));
        }
        await call(camera,'PUT','/posts/'+post.id+'/restrict',undefined,204);
        await call(viewer,'HEAD','/media/'+media.id,undefined,404);
        await call(viewer,'HEAD','/media/'+media.id+'?variant=poster',undefined,404);
      } finally { rmSync(folder,{recursive:true,force:true}); }
    });

    await t.test('private activity pages and detail recheck access; only explicitly selected visible events are acknowledged', async()=>{
      const owner=await account('activity_owner'),actors=await Promise.all([0,1,2,3].map(i=>account('activity_voice_'+i)));
      const subject=await publish(owner,'The owner’s activity subject'),events=[];
      await action(actors[0],subject.id,'nod');await action(actors[0],subject.id,'save');
      assert.deepEqual((await call(owner,'GET','/activity?receipt=1')).items,[]); // neither private acknowledgement exposes its actor
      for(let i=0;i<32;i++){
        const actor=actors[i%actors.length];
        const row=await publish(actor,'Reply '+i,{kind:'reply',parentId:subject.id});events.push({id:row.id,actor});
      }
      const page=(a,unread,before)=>call(a,'GET',link('/activity',{receipt:'1',unread:String(unread),...(before?{before}:{})}));
      const first=await page(owner,true),second=await page(owner,true,first.nextBefore);
      assert.equal(first.viewerId,owner.id);assert.equal(first.unreadOnly,true);assert.equal(first.requestedBefore,null);
      assert.equal(first.items.length,30);assert.equal(second.items.length,2);assert.equal(second.requestedBefore,first.nextBefore);
      assert.equal(new Set([...first.items,...second.items].map(x=>x.eventId)).size,32);
      assert.deepEqual((await page(outsider,false)).items,[]);
      const last=events.at(-1),beforeDetail=(await call(owner,'GET','/activity/unread')).count;
      const detail=await call(owner,'GET','/activity/'+last.id);
      assert.equal(detail.viewerId,owner.id);assert.equal(detail.event.id,last.id);assert.equal(detail.event.author.id,last.actor.id);
      assert.equal(detail.subject.id,subject.id);assert.equal(detail.subject.author.id,owner.id);assert.equal(detail.event.parentId,subject.id);
      assert.equal((await call(owner,'GET','/activity/unread')).count,beforeDetail);
      await call(outsider,'GET','/activity/'+last.id,undefined,404);
      const later=await publish(actors[1],'After first page',{kind:'quote',originalId:subject.id});
      const quoteDetail=await call(owner,'GET','/activity/'+later.id);assert.equal(quoteDetail.event.original.id,subject.id);
      const repost=await publish(actors[2],'',{kind:'repost',originalId:subject.id});
      assert.equal((await call(owner,'GET','/activity/'+repost.id)).event.original.id,subject.id);
      await call(owner,'PUT','/mutes/'+last.actor.id,{enabled:true},204);
      assert.ok((await page(owner,false)).items.every(e=>e.actor.id!==last.actor.id));
      await call(owner,'GET','/activity/'+last.id,undefined,404);
      const selected=[events[0].id,last.id],proof=await call(owner,'PUT','/activity/read?receipt=1',{eventIds:selected});
      assert.deepEqual(proof,{viewerId:owner.id,requestedEventIds:[...selected].sort(),readEventIds:[events[0].id]});
      let visible=await page(owner,true);assert.ok(visible.items.some(e=>e.eventId===later.id));assert.ok(!visible.items.some(e=>e.eventId===events[0].id));
      const denied=await call(outsider,'PUT','/activity/read?receipt=1',{eventIds:[later.id]});assert.deepEqual(denied.readEventIds,[]);
      const seen=(await page(owner,false)).items.find(e=>e.eventId===events[0].id).readAt;
      await call(owner,'PUT','/activity/read?receipt=1',{eventIds:[events[0].id]});
      assert.equal((await page(owner,false)).items.find(e=>e.eventId===events[0].id).readAt,seen);
      await action(owner,later.id,'hide');await call(owner,'GET','/activity/'+later.id,undefined,404);
      assert.ok(!(await page(owner,false)).items.some(e=>e.eventId===later.id));
      await action(owner,later.id,'hide',false);
      await request('POST','/api/v2/blocks/'+actors[2].id,{actor:owner,expected:200});
      await call(owner,'GET','/activity/'+repost.id,undefined,404);
      await request('DELETE','/api/v2/blocks/'+actors[2].id,{actor:owner,expected:200});
      await call(actors[1],'PUT','/posts/'+later.id+'/restrict',undefined,204);
      await call(owner,'GET','/activity/'+later.id,undefined,404);
      assert.ok(!(await page(owner,true)).items.some(e=>e.eventId===later.id));
      await call(owner,'DELETE','/posts/'+subject.id,undefined,204);
      assert.deepEqual((await page(owner,false)).items,[]);assert.equal((await call(owner,'GET','/activity/unread')).count,0);
      const after=await call(owner,'PUT','/activity/read?receipt=1',{eventIds:[events[0].id]});assert.deepEqual(after.readEventIds,[]);
    });

    await t.test('replies, followed preview, private activity, and mutual block', async () => {
      const subject = await publish(camera, 'original for the discussion');
      const reply = await publish(books, 'followed reader reply', { kind: 'reply', parentId: subject.id });
      const quote = await publish(viewer, 'quote with a separate caption', { kind: 'quote', originalId: subject.id });
      const projectedSource = (await call(viewer, 'GET', '/posts/' + quote.id)).original;
      const originalSource = await call(viewer, 'GET', '/posts/' + subject.id);
      assert.equal(projectedSource.id, subject.id);
      assert.equal(projectedSource.audience, originalSource.audience);
      assert.equal(projectedSource.createdAt, originalSource.createdAt);
      const latest = await call(viewer, 'GET', '/posts/' + subject.id + '/replies');
      assert.equal(latest.viewerId, viewer.id); assert.equal(latest.rootId, subject.id);
      assert.deepEqual(rowIDs(latest), [reply.id]);
      const relevant = await call(viewer, 'GET', '/posts/' + subject.id + '/replies?order=relevant');
      assert.deepEqual(rowIDs(relevant), [reply.id]);
      const around = await feed(viewer, 'following', { anchor: subject.id });
      assert.equal(around.items[around.anchorIndex].followedReply.id, reply.id);
      const before = await call(camera, 'GET', '/activity');
      const ids = before.items.map(item => item.id ?? item.eventId);
      assert.ok(ids.includes(reply.id) && ids.includes(quote.id));
      await call(camera, 'PUT', '/activity/read', { eventIds: [reply.id, quote.id] });
      const count = await call(camera, 'GET', '/activity/unread');
      assert.equal(count.count, 0);
      await request('POST', '/api/v2/blocks/' + camera.id, { actor: viewer, expected: 200 });
      await call(viewer, 'GET', '/posts/' + subject.id, undefined, 404);
      await call(camera, 'GET', '/posts/' + quote.id, undefined, 404);
      const hiddenSource=await call(viewer,'GET','/posts/'+quote.id);
      assert.equal(hiddenSource.originalUnavailable,true);
      assert.equal(hiddenSource.original,null);
      await call(viewer, 'GET', '/posts/' + reply.id, undefined, 404);
      await request('DELETE', '/api/v2/blocks/' + camera.id, { actor: viewer, expected: 200 });
    });
    await t.test('reply windows bind exact parent, viewer, order and ranking revision without leaking withdrawn threads',async(thread)=>{
      const actors=await Promise.all(['thread_root','thread_follow','thread_reader','thread_peer','thread_other','thread_last'].map(n=>account(n)));
      const [owner,followed,reader,peer]=actors;
      const root=await publish(owner,'ñ'.repeat(370)),second=await publish(owner,'Another discussion');
      const counts=[11,10,10,2,2,2],rows=[];for(let i=0;i<Math.max(...counts);i++){for(let a=0;a<actors.length;a++){
        if(i>=counts[a])continue;
        const x=await publish(actors[a],'response '+i+' '+a,{kind:'reply',parentId:root.id});rows.push({id:x.id,author:actors[a].id,seq:rows.length});
      }}
      const different=await publish(peer,'belongs in a different discussion',{kind:'reply',parentId:second.id});
      const withheld=await publish(peer,'private child',{kind:'reply',parentId:root.id,audience:'connections'});
      await call(reader,'PUT','/following/'+followed.id,{enabled:true},204);
      const read=(who,id,order,cursor='',status=200)=>call(who,'GET',link('/posts/'+id+'/discussion',{order,...(cursor?{cursor}:{})}),undefined,status);
      await request('GET','/api/v2/updates/posts/'+root.id+'/discussion',{expected:401});
      await read(reader,root.id,'arbitrary','',400);
      const pages={};
      for(const order of ['latest','relevant']){
        const a=await read(reader,root.id,order);pages[order]=a;
        assert.equal(a.viewerId,reader.id);assert.equal(a.rootId,root.id);assert.equal(a.order,order);assert.equal(a.requestedCursor,'');
        assert.equal(a.parent.id,root.id);assert.equal(a.parent.author.id,owner.id);assert.equal(a.parent.body,'ñ'.repeat(360));assert.equal(a.parent.hasMore,true);
        assert.equal(a.items.length,30);assert.match(a.next,/^r1\.[0-9]+\.[0-3]\.[0-9]+\.[0-9a-f]{64}$/);
        const b=await read(reader,root.id,order,a.next);assert.equal(b.requestedCursor,a.next);assert.equal(b.next,null);
        const all=[...a.items,...b.items];assert.equal(all.length,37);assert.ok(all.every(x=>x.parentId===root.id && x.kind==='reply'));
        assert.ok(!all.some(x=>x.id===withheld.id || x.id===different.id));
        const priority=who=>order==='latest'?0:(who===owner.id?3:who===followed.id?2:who===reader.id?1:0);
        const expected=[...rows].sort((l,r)=>priority(r.author)-priority(l.author)||r.seq-l.seq).map(x=>x.id);
        assert.deepEqual(all.map(x=>x.id),expected);
      }
      const cursor=pages.relevant.next;
      await read(peer,root.id,'relevant',cursor,409);await read(reader,second.id,'relevant',cursor,409);
      await read(reader,root.id,'latest',cursor,409);await read(reader,root.id,'relevant',cursor.slice(0,-1)+(cursor.endsWith('0')?'1':'0'),409);
      const added=await publish(peer,'later reply',{kind:'reply',parentId:root.id});
      assert.ok(!(await read(reader,root.id,'latest',pages.latest.next)).items.some(x=>x.id===added.id));
      // The old relevant window ends its first page in a *higher* tier than the new reply.
      // Without a publication cutoff, that late arrival would incorrectly appear on page two.
      assert.ok(!(await read(reader,root.id,'relevant',cursor)).items.some(x=>x.id===added.id));
      const refreshedRelevant=await read(reader,root.id,'relevant');assert.ok((await read(reader,root.id,'relevant',refreshedRelevant.next)).items.some(x=>x.id===added.id));
      assert.equal((await read(reader,root.id,'latest')).items[0].id,added.id);
      await thread.test('cancel returns to the exact old page; a guarded send refreshes the chosen order and honors withdrawal',async()=>{
        const sendPath='/posts/'+root.id+'/discussion',key=randomUUID();
        const msg={clientId:key,kind:'reply',parentId:root.id,audience:'public',body:'reply from an older Relevant page'};
        const live=await read(reader,root.id,'relevant'),resume=live.next;
        const prior=await read(reader,root.id,'relevant',resume);
        assert.ok(resume && prior.items.length>0);
        const status=()=>call(reader,'GET','/publication-receipts/'+key);
        const unseen={viewerId:reader.id,clientId:key,state:'notObserved'};
        // Merely opening then closing the writer never amends a thread or a receipt.
        assert.deepEqual((await read(reader,root.id,'relevant',resume)).items,prior.items);
        assert.deepEqual(await status(),unseen);
        await call(reader,'POST','/posts/'+second.id+'/discussion',msg,400);
        await call(reader,'POST',sendPath,{...msg,kind:'post',parentId:''},400);
        await call(reader,'POST',sendPath,{...msg,draftRevision:1},400);
        await action(reader,root.id,'hide');
        await call(reader,'POST',sendPath,msg,404);await read(reader,root.id,'relevant',resume,404);
        assert.deepEqual(await status(),unseen);
        await action(reader,root.id,'hide',false);
        await call(reader,'PUT','/mutes/'+owner.id,{enabled:true},204);
        await call(reader,'POST',sendPath,msg,404);assert.deepEqual(await status(),unseen);
        await call(reader,'PUT','/mutes/'+owner.id,{enabled:false},204);
        // Changing the graph invalidates the previous Relevant generation, even if the final graph looks identical.
        await read(reader,root.id,'relevant',resume,409);
        const currentBoundary=(await read(reader,root.id,'relevant')).next;
        const preceding=await read(reader,root.id,'relevant',currentBoundary);
        const confirmation=await call(reader,'POST',sendPath,msg,201);receipts.push({actor:reader,id:confirmation.id});
        assert.match(confirmation.id,/^[a-f0-9]{36}$/);assert.notEqual(confirmation.id,root.id);
        assert.deepEqual(confirmation,{id:confirmation.id,clientId:key,parentId:root.id,viewerId:reader.id,replayed:false});
        const first=await read(reader,root.id,'relevant');assert.equal(first.requestedCursor,'');
        assert.ok(first.items.some(n=>n.id===confirmation.id && n.parentId===root.id && n.author.id===reader.id));
        assert.deepEqual(rowIDs(await read(reader,root.id,'relevant',currentBoundary)),rowIDs(preceding));
        await action(reader,root.id,'not-interested');
        await read(reader,root.id,'relevant','',404);
        assert.deepEqual(await call(reader,'POST',sendPath,msg),{...confirmation,replayed:true});
        await call(reader,'POST',sendPath,{...msg,clientId:randomUUID()},404);
        await call(reader,'POST',sendPath,{...msg,body:'a different reply'},409);
        await action(reader,root.id,'not-interested',false);
        assert.equal((await read(reader,root.id,'latest')).items.filter(n=>n.id===confirmation.id).length,1);
      });
      await thread.test('report another person’s exact reply, recover only the private receipt, and return to the same page',async()=>{
        const reporter=await account('thread_reporter');
        const own=await publish(reporter,'My own response',{kind:'reply',parentId:root.id});
        const beginning=await read(reporter,root.id,'latest'),edge=beginning.next;
        assert.ok(edge);
        const page=await read(reporter,root.id,'latest',edge);
        const chosen=page.items.find(x=>x.author.id!==reporter.id && x.author.id!==owner.id);
        assert.ok(chosen && chosen.parentId===root.id);
        const path=(parent,reply)=>'/posts/'+parent+'/discussion/'+reply+'/report?receipt=1';
        const report={reason:'harassment',details:'羽'.repeat(499)+'🪶'};
        const send=(who,parent,reply,body=report,expected=202)=>call(who,'POST',path(parent,reply),body,expected);
        // Opening/cancelling the form re-reads the old boundary and files nothing.
        assert.deepEqual(rowIDs(await read(reporter,root.id,'latest',edge)),rowIDs(page));
        await call(reporter,'GET','/posts/'+chosen.id+'/report',undefined,404);
        await request('POST','/api/v2/updates'+path(root.id,chosen.id),{body:report,expected:401});
        await send(reporter,second.id,chosen.id,report,404);await send(reporter,root.id,different.id,report,404);
        await send(reporter,root.id,own.id,report,404);await send(reporter,root.id,withheld.id,report,404);
        await send(reporter,root.id,root.id,report,404);
        await send(reporter,root.id,chosen.id,{...report,reason:'unknown'},400);
        await send(reporter,root.id,chosen.id,{...report,details:report.details+'a'},400);
        await action(reporter,root.id,'hide');
        await send(reporter,root.id,chosen.id,report,404);await action(reporter,root.id,'hide',false);
        await call(reporter,'PUT','/mutes/'+chosen.author.id,{enabled:true},204);
        await send(reporter,root.id,chosen.id,report,404);
        await call(reporter,'PUT','/mutes/'+chosen.author.id,{enabled:false},204);
        const ack={received:true,viewerId:reporter.id,postId:chosen.id,rootId:root.id};
        const both=await Promise.all([send(reporter,root.id,chosen.id),send(reporter,root.id,chosen.id)]);
        assert.deepEqual(both,[ack,ack]);assert.deepEqual(rowIDs(await read(reporter,root.id,'latest',edge)),rowIDs(page));
        const status=await call(reporter,'GET','/posts/'+chosen.id+'/report');
        assert.equal(status.postId,chosen.id);assert.equal(status.status,'received');
        assert.equal(status.details,undefined);assert.equal(status.reason,undefined);
        await call(peer,'GET','/posts/'+chosen.id+'/report',undefined,404);
        await action(reporter,root.id,'hide');
        await read(reporter,root.id,'latest',edge,404);
        assert.deepEqual(await send(reporter,root.id,chosen.id),ack);
        await send(reporter,second.id,chosen.id,report,404);
        await send(reporter,root.id,chosen.id,{reason:'spam',details:''},409);
        const unreported=page.items.find(x=>x.id!==chosen.id && x.author.id!==reporter.id);
        assert.ok(unreported);await send(reporter,root.id,unreported.id,report,404);
      });
      await call(reader,'PUT','/following/'+followed.id,{enabled:false},204);
      await read(reader,root.id,'relevant',cursor,409);await read(reader,root.id,'latest',pages.latest.next);
      await action(reader,root.id,'hide');await read(reader,root.id,'latest','',404);await action(reader,root.id,'hide',false);
      await call(reader,'PUT','/mutes/'+owner.id,{enabled:true},204);await read(reader,root.id,'relevant','',404);
      await call(reader,'PUT','/mutes/'+owner.id,{enabled:false},204);
      await call(owner,'PUT','/posts/'+root.id+'/restrict',undefined,204);
      await read(reader,root.id,'latest',pages.latest.next,404);await read(reader,root.id,'relevant','',404);
      const revKey=randomUUID();
      await call(reader,'POST','/posts/'+root.id+'/discussion',{clientId:revKey,kind:'reply',parentId:root.id,audience:'public',body:'withdrawn while writing'},404);
      assert.deepEqual(await call(reader,'GET','/publication-receipts/'+revKey),{viewerId:reader.id,clientId:revKey,state:'notObserved'});
      const otherPage=await read(reader,second.id,'latest');assert.deepEqual(rowIDs(otherPage),[different.id]);
    });
  } finally {
    // Real API deletions are checked; the Go fixture also drops the random DB
    // on interruption or failure, removing every account and associated row.
    for (const { actor, id } of receipts.reverse()) {
      await call(actor, 'DELETE', '/posts/' + id, undefined, 204);
    }
    if (inventory.length) await call(viewer, 'GET', '/posts/' + inventory.at(-1), undefined, 404);
  }
  for (const [surface, samples] of timings) {
    if (surface === 'other') continue;
    const sorted = [...samples].sort((a, b) => a - b);
    const p95 = sorted[Math.ceil(sorted.length * 0.95) - 1];
    t.diagnostic(surface + ': ' + sorted.length + ' loopback responses; p95 ' + p95.toFixed(1) + ' ms (synthetic lab only)');
  }
});
