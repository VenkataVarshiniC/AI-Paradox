import styles from './Panel.module.css'

export default function Panel({ title, sub, children, className = '' }) {
  return (
    <section className={`${styles.panel} ${className}`}>
      {title && (
        <div className={styles.head}>
          <h2 className={styles.title}>{title}</h2>
          {sub && <p className={styles.sub}>{sub}</p>}
        </div>
      )}
      {children}
    </section>
  )
}
