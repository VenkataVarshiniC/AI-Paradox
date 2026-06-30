import styles from './TierList.module.css'

const TIER_COLOR = {
  Lagging: 'var(--signal-neg)',
  Experimenting: '#BA7517',
  Scaling: '#185FA5',
  'High Performer': 'var(--signal-pos)',
}

export default function TierList({ tiers, total }) {
  const ordered = ['Lagging', 'Experimenting', 'Scaling', 'High Performer']
  const sorted = [...tiers].sort(
    (a, b) => ordered.indexOf(a.capability_tier) - ordered.indexOf(b.capability_tier)
  )

  return (
    <div className={styles.list}>
      {sorted.map((t) => {
        const pct = total ? Math.round((t.count / total) * 100) : 0
        return (
          <div className={styles.row} key={t.capability_tier}>
            <div className={styles.dot} style={{ background: TIER_COLOR[t.capability_tier] }} />
            <div className={styles.name}>{t.capability_tier}</div>
            <div className={styles.track}>
              <div
                className={styles.fill}
                style={{ width: `${pct}%`, background: TIER_COLOR[t.capability_tier] }}
              />
            </div>
            <div className={styles.count}>
              {t.count} <span className={styles.pct}>({pct}%)</span>
            </div>
            <div
              className={styles.roi}
              style={{ color: t.avg_roi >= 0 ? 'var(--signal-pos)' : 'var(--signal-neg)' }}
            >
              {t.avg_roi >= 0 ? '+' : ''}
              {t.avg_roi.toFixed(1)}%
            </div>
          </div>
        )
      })}
    </div>
  )
}
