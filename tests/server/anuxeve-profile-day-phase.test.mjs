import test from 'node:test'
import assert from 'node:assert/strict'
import { profileDayPhase } from '../../src/lib/anuxeve/profile-day-phase.ts'

test('every local clock hour belongs to exactly one profile phase', () => {
  const expected = [
    ...Array(5).fill('night'), ...Array(5).fill('morning'),
    ...Array(7).fill('noon'), ...Array(4).fill('evening'), ...Array(3).fill('night'),
  ]
  assert.deepEqual(Array.from({length:24}, (_, hour) => profileDayPhase(hour)), expected)
})
test('invalid clock hours are rejected', () => {
  for (const hour of [-1, 24, NaN, Infinity, 5.5]) assert.throws(() => profileDayPhase(hour), RangeError)
})
