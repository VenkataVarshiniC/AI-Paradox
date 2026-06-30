import styles from './PageHeader.module.css'

export default function PageHeader({ eyebrow, title, sub }) {
  return (
    <header className={styles.header}>
      {eyebrow && <div className="eyebrow">{eyebrow}</div>}
      <h1 className={styles.title}>{title}</h1>
      {sub && <p className={styles.sub}>{sub}</p>}
    </header>
  )
}
