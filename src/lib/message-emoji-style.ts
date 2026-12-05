import { readFileSync } from 'node:fs'
import path from 'node:path'

const asset = 'services/anuxeve/emoji/reaction-objects.txt'
let table: Set<string> | undefined

export function isBurstEmoji(content: string): boolean {
  try {
    table ??= new Set(readFileSync(path.join(process.cwd(), asset), 'utf8').split(/\r?\n/)
      .filter(line => line.length > 0 && !line.startsWith('# ')))
  } catch {
    // A missing shared reaction catalogue must not make arbitrary text
    // eligible for animated rendering. Normal text transport is unaffected.
    return false
  }
  return table.has(content.trim())
}

export function dropsEmojiStyle(payload: string | null, content: string): boolean {
  if (payload === null) return false
  try { return JSON.parse(payload)?.effect === 'emoji_burst' && !isBurstEmoji(content) }
  catch { return false }
}
