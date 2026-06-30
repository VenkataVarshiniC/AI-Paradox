import styles from './States.module.css'

export function Loading({ label = 'Loading data…' }) {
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
      <div className={styles.errorTitle}>Couldn't load this data</div>
      <p className={styles.errorMsg}>{message || 'Check that the backend API is running on port 8000.'}</p>
      {onRetry && (
        <button className={styles.retryBtn} onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  )
}
