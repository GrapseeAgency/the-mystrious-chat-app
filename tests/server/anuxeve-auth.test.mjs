import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { DatabaseSync } from 'node:sqlite'
import { hashPassword,verifyPassword,normalizeEmail,validPassword,adultBirthDate,createOtp,createChallengeId,otpDigest,validOtp } from '../../src/lib/anuxeve/auth-crypto.ts'
test('password KDF is salted and verifies only the right password',async()=>{
  const password='a long test password without secrets'
  const a=await hashPassword(password),b=await hashPassword(password)
  assert.notEqual(a,b);assert.ok(!a.includes(password))
  assert.equal(await verifyPassword(password,a),true)
  assert.equal(await verifyPassword(password+'x',a),false)
  assert.equal(await verifyPassword(password,null),false)
  assert.equal(validPassword('short'),false)
  assert.equal(validPassword('🌳'.repeat(100)),false)
})
test('DOB is calendar-valid and adult-only at exact boundary',()=>{
  const now=new Date('2026-12-02T00:00:00Z')
  assert.equal(adultBirthDate('2008-12-02',now),true)
  assert.equal(adultBirthDate('2008-12-03',now),false)
  assert.equal(adultBirthDate('2000-02-30',now),false)
  assert.equal(adultBirthDate('2027-01-01',now),false)
  assert.equal(normalizeEmail(' Test@Example.COM '),'test@example.com')
  assert.equal(normalizeEmail('test@bad'),null)
})
test('OTP digest binds code to recipient, purpose and unguessable challenge',()=>{
  const secret='test-only-key'.repeat(4),id=createChallengeId(),code=createOtp()
  assert.match(id,/^[a-f0-9]{48}$/);assert.match(code,/^[0-9]{6}$/)
  const hash=otpDigest(secret,id,'signup','a@example.com',code)
  assert.equal(validOtp(secret,id,'signup','a@example.com',code,hash),true)
  assert.equal(validOtp(secret,id,'reset','a@example.com',code,hash),false)
  assert.equal(validOtp(secret,id,'signup','b@example.com',code,hash),false)
  assert.equal(validOtp(secret,createChallengeId(),'signup','a@example.com',code,hash),false)
})
test('auth migration stores credentials separately, enforces unique email and cascades deletion',()=>{
  const db=new DatabaseSync(':memory:')
  try{
    db.exec("PRAGMA foreign_keys=ON;CREATE TABLE User(id TEXT PRIMARY KEY);INSERT INTO User VALUES('a'),('b');")
    db.exec(readFileSync(new URL('../../prisma/patches/20261202_anuxeve_auth.sql',import.meta.url),'utf8'))
    db.exec("INSERT INTO AnuxeveCredential VALUES('a','a@example.com','hash','2000-01-01','oak',0)")
    assert.throws(()=>db.exec("INSERT INTO AnuxeveCredential VALUES('b','a@example.com','hash','2000-01-01','pine',0)"))
    assert.throws(()=>db.exec("UPDATE AnuxeveCredential SET treeStyle='unknown'"))
    db.exec("DELETE FROM User WHERE id='a'")
    assert.equal(db.prepare("SELECT COUNT(*) AS n FROM AnuxeveCredential").get().n,0)
  }finally{db.close()}
})
