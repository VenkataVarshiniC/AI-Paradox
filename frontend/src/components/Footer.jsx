import styles from './Footer.module.css'

export default function Footer() {
  return (
    <footer className={styles.footer}>
      <div className={`${styles.inner} container`}>
        <div className={styles.left}>
          <div className={styles.brand}>
            <span className={styles.brandMark}>AI</span>
            <span className={styles.brandText}>Adoption Paradox</span>
          </div>
          <p className={styles.tagline}>
            A data-driven framework for enterprise AI transformation.
          </p>
        </div>
        <div className={styles.right}>
          <div className={styles.metaRow}>
            <span className={styles.metaLabel}>Model</span>
            <span className={styles.metaVal}>Gradient Boosting · R² 0.91</span>
          </div>
          <div className={styles.metaRow}>
            <span className={styles.metaLabel}>Dataset</span>
            <span className={styles.metaVal}>500 companies · 8 industries</span>
          </div>
          <div className={styles.metaRow}>
            <span className={styles.metaLabel}>Grounded in</span>
            <span className={styles.metaVal}>MIT NANDA · McKinsey 2025</span>
          </div>
        </div>
      </div>
      <div className={`${styles.bar} container`}>
        <span>Prototype v1 · {new Date().getFullYear()}</span>
        <span>Stack: FastAPI · PostgreSQL · scikit-learn · React</span>
      </div>
    </footer>
  )
}
