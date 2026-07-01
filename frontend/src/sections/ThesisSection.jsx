import { motion } from 'framer-motion'
import ParadoxHero from '../components/ParadoxHero.jsx'
import AnimatedNumber from '../components/AnimatedNumber.jsx'
import Reveal from '../components/Reveal.jsx'
import styles from './ThesisSection.module.css'

const STATS = [
  { value: '6', suffix: '%', label: 'High performers', tone: 'amber' },
  { value: '22.5', suffix: '%', label: 'Avg realized ROI', tone: 'mint' },
  { value: '28.6', suffix: '%', label: 'Negative ROI', tone: 'coral' },
  { value: '0.6', suffix: '%', label: 'ROI variance from spend', tone: 'lo' },
]

const TONE_COLOR = { amber: 'var(--amber)', mint: 'var(--mint)', coral: 'var(--coral)', lo: 'var(--text-lo)' }

export default function ThesisSection() {
  return (
    <section id="thesis" className={styles.section}>
      {/* Background glow blobs */}
      <div className={styles.blobViolet} />
      <div className={styles.blobMint} />

      <div className={`${styles.inner} container`}>
        <motion.div
          className={styles.eyebrowWrap}
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
        >
          <span className="eyebrow" style={{ color: 'var(--violet-bright)' }}>
            The AI Adoption Paradox · 500 Enterprises · 8 Industries
          </span>
        </motion.div>

        <motion.h1
          className={styles.headline}
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.1, ease: [0.16, 1, 0.3, 1] }}
        >
          Billions spent.
          <br />
          <span className="gradient-text">22% realized.</span>
        </motion.h1>

        <motion.p
          className={styles.sub}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.2, ease: [0.16, 1, 0.3, 1] }}
        >
          Investment size barely predicts AI return. What does: whether
          your organization actually redesigned how work gets done — and whether
          leadership stayed aligned past the pilot.
        </motion.p>

        <Reveal delay={0.3}>
          <ParadoxHero />
        </Reveal>

        <div className={styles.statsGrid}>
          {STATS.map((s, i) => (
            <Reveal key={s.label} delay={0.4 + i * 0.08}>
              <div className={styles.statCard}>
                <div className={styles.statValue} style={{ color: TONE_COLOR[s.tone] }}>
                  <AnimatedNumber value={s.value} suffix={s.suffix} duration={1200} />
                </div>
                <div className={styles.statLabel}>{s.label}</div>
              </div>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  )
}
