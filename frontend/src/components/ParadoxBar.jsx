import styles from './ParadoxBar.module.css'

/**
 * The signature visual of the product: a single horizontal bar split
 * into "capital deployed" vs "value actually realized" — the gap IS the paradox.
 */
export default function ParadoxBar({ investedLabel = '100% capital deployed', realizedPct, realizedLabel }) {
  return (
    <div className={styles.wrap}>
      <div className={styles.track}>
        <div className={styles.realized} style={{ width: `${Math.max(realizedPct, 3)}%` }}>
          {realizedPct >= 14 && <span className={styles.realizedLabel}>{realizedPct}%</span>}
        </div>
        <div className={styles.gap}>
          {realizedPct < 14 && <span className={styles.gapLabelLeft}>{realizedPct}%</span>}
        </div>
      </div>
      <div className={styles.captions}>
        <span>{realizedLabel || 'Value realized'}</span>
        <span>{investedLabel}</span>
      </div>
    </div>
  )
}
