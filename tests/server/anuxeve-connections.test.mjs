import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { DatabaseSync } from 'node:sqlite'
import { canonicalPair, transitionConnection, viewConnection, growthStage } from '../../src/lib/anuxeve/connection-state.ts'
const none={state:'none',requesterId:null,revision:0}

test('Spark requires explicit recipient consent; revisions reject stale requests',()=>{
  assert.deepEqual(canonicalPair('b','a'),['a','b'])
  assert.throws(()=>canonicalPair('a','a'))
  const pending=transitionConnection(none,'a','spark',0)
  assert.equal(viewConnection(pending,'a'),'outgoing')
  assert.equal(viewConnection(pending,'b'),'incoming')
  assert.throws(()=>transitionConnection(pending,'a','accept',1))
  assert.throws(()=>transitionConnection(pending,'b','spark',1))
  assert.throws(()=>transitionConnection(pending,'b','accept',0))
  const accepted=transitionConnection(pending,'b','accept',1)
  assert.equal(viewConnection(accepted,'a'),'connected')
  const removed=transitionConnection(accepted,'a','remove',2)
  assert.equal(removed.state,'none')
  assert.throws(()=>transitionConnection(removed,'b','accept',1))
  const next=transitionConnection(removed,'b','spark',3)
  assert.equal(viewConnection(next,'a'),'incoming')
  assert.throws(()=>transitionConnection(next,'a','accept',1))
  assert.equal(transitionConnection(next,'a','decline',4).state,'none')
  assert.equal(transitionConnection(pending,'a','cancel',1).state,'none')
})

test('SQLite patch blocks either direction, retires connections, never resurrects after unblock',()=>{
  const db=new DatabaseSync(':memory:')
  try {
    db.exec("PRAGMA foreign_keys=ON; CREATE TABLE User(id TEXT PRIMARY KEY); CREATE TABLE UserBlock(blockerId TEXT,blockedId TEXT,PRIMARY KEY(blockerId,blockedId)); INSERT INTO User VALUES('a'),('b');")
    db.exec(readFileSync(new URL('../../prisma/patches/20261202_anuxeve_connections.sql',import.meta.url),'utf8'))
    db.exec("INSERT INTO AnuxeveConnection VALUES('a','b','a','accepted',2,0)")
    db.exec("INSERT INTO UserBlock VALUES('b','a')")
    assert.deepEqual({...db.prepare("SELECT state,requesterId,revision FROM AnuxeveConnection").get()},{state:'none',requesterId:null,revision:3})
    assert.throws(()=>db.exec("UPDATE AnuxeveConnection SET state='pending',requesterId='a'"))
    db.exec("DELETE FROM UserBlock")
    assert.equal(db.prepare("SELECT state FROM AnuxeveConnection").get().state,'none')
    assert.throws(()=>db.exec("UPDATE AnuxeveConnection SET state='accepted',requesterId='z'"))
    db.exec("UPDATE AnuxeveConnection SET state='pending',requesterId='b',revision=4")
    db.exec("DELETE FROM User WHERE id='a'")
    assert.equal(db.prepare("SELECT COUNT(*) AS n FROM AnuxeveConnection").get().n,0)
  } finally {db.close()}
})

test('living tree growth is bounded, increases with genuine activity and recedes as activity expires',()=>{
  assert.equal(growthStage(0,0,0),0)
  assert.ok(growthStage(10,3,2)>growthStage(0,0,0))
  assert.equal(growthStage(1e6,1e6,1e6),5)
  assert.ok(growthStage(1,0,2)<growthStage(100,5,2))
})
