import styles from './States.module.css'

export function Loading({ label = 'Loading…' }) {
  return (
    <div className={styles.loading}>
      <div className={styles.spinner} />
      <span>{label}</span>
    </div>
  )
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className={styles.error}>
      <p className={styles.errorTitle}>Couldn't load data</p>
      <p className={styles.errorMsg}>{message || 'Make sure the backend is running on port 8000.'}</p>
      {onRetry && <button className={styles.retry} onClick={onRetry}>Try again</button>}
    </div>
  )
}
