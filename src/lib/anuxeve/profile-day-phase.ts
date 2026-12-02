/** Anuxeve's automatic Basic profile scene follows the device's local clock.
 * No location permission, network request, or exported time-zone information.
 * Close the one-hour gaps in the Notion timeline using half-open intervals.
 */
export type ProfileDayPhase = 'morning' | 'noon' | 'evening' | 'night'
export function profileDayPhase(hour: number): ProfileDayPhase {
  if (!Number.isInteger(hour) || hour < 0 || hour > 23) throw new RangeError('Expected a local clock hour (0–23)')
  if (hour >= 5 && hour < 10) return 'morning'
  if (hour >= 10 && hour < 17) return 'noon'
  if (hour >= 17 && hour < 21) return 'evening'
  return 'night'
}
