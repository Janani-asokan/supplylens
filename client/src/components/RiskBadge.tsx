import type { RiskLevel } from '../types'

export function RiskBadge({ level }: { level: RiskLevel }) {
  return <span className={`risk-badge risk-${level}`}><span />{level}</span>
}

