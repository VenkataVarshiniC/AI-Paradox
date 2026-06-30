import styles from './FeatureBars.module.css'

export default function FeatureBars({ features, maxScale = 30 }) {
  const isLowSignal = (f) => f.feature === 'ai_investment_m' || f.feature === 'pilot_count'

  return (
    <div className={styles.list}>
      {features.map((f) => (
        <div className={styles.row} key={f.feature}>
          <div className={styles.label}>{f.label}</div>
          <div className={styles.track}>
            <div
              className={`${styles.fill} ${isLowSignal(f) ? styles.fillMuted : ''}`}
              style={{ width: `${Math.min((f.importance / maxScale) * 100, 100)}%` }}
            />
          </div>
          <div className={styles.pct}>{f.importance.toFixed(1)}%</div>
        </div>
      ))}
    </div>
  )
}
