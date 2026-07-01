import { useEffect, useRef, useState } from 'react'
import { motion, useInView } from 'framer-motion'
import styles from './ParadoxHero.module.css'

// Generates a believable "capital deployed" curve (steep, steady climb)
// vs "value realized" curve (lags badly, the gap IS the story)
function genPath(points, w, h, variance = 0) {
  const step = w / (points.length - 1)
  return points
    .map((p, i) => {
      const x = i * step
      const y = h - (p / 100) * h
      return `${i === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)}`
    })
    .join(' ')
}

const CAPITAL = [4, 12, 22, 34, 47, 58, 68, 76, 84, 90, 95, 100]
const REALIZED = [3, 7, 11, 15, 18, 20, 21, 21.5, 22, 22.2, 22.4, 22.5]

const W = 900
const H = 340

export default function ParadoxHero() {
  const ref = useRef(null)
  const isInView = useInView(ref, { once: true, margin: '-10%' })

  const capitalPath = genPath(CAPITAL, W, H)
  const realizedPath = genPath(REALIZED, W, H)
  const realizedAreaPath = `${realizedPath} L ${W} ${H} L 0 ${H} Z`

  return (
    <div className={styles.wrap} ref={ref}>
      <svg viewBox={`0 0 ${W} ${H}`} className={styles.svg} preserveAspectRatio="none">
        <defs>
          <linearGradient id="capitalGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="var(--violet-bright)" stopOpacity="0.35" />
            <stop offset="100%" stopColor="var(--violet-bright)" stopOpacity="0" />
          </linearGradient>
          <linearGradient id="realizedGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="var(--mint)" stopOpacity="0.4" />
            <stop offset="100%" stopColor="var(--mint)" stopOpacity="0" />
          </linearGradient>
          <filter id="glow">
            <feGaussianBlur stdDeviation="4" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>

        {/* Grid lines */}
        {[0.25, 0.5, 0.75].map((f) => (
          <line
            key={f}
            x1="0"
            x2={W}
            y1={H * f}
            y2={H * f}
            stroke="var(--border-dark)"
            strokeWidth="1"
            strokeDasharray="4 6"
          />
        ))}

        {/* Capital deployed - fills + line */}
        <motion.path
          d={`${capitalPath} L ${W} ${H} L 0 ${H} Z`}
          fill="url(#capitalGrad)"
          initial={{ opacity: 0 }}
          animate={isInView ? { opacity: 1 } : {}}
          transition={{ duration: 1, delay: 0.8 }}
        />
        <motion.path
          d={capitalPath}
          fill="none"
          stroke="var(--violet-bright)"
          strokeWidth="3"
          strokeLinecap="round"
          filter="url(#glow)"
          initial={{ pathLength: 0 }}
          animate={isInView ? { pathLength: 1 } : {}}
          transition={{ duration: 1.8, ease: [0.16, 1, 0.3, 1] }}
        />

        {/* Realized value - fills + line, draws second */}
        <motion.path
          d={realizedAreaPath}
          fill="url(#realizedGrad)"
          initial={{ opacity: 0 }}
          animate={isInView ? { opacity: 1 } : {}}
          transition={{ duration: 1, delay: 1.4 }}
        />
        <motion.path
          d={realizedPath}
          fill="none"
          stroke="var(--mint)"
          strokeWidth="3"
          strokeLinecap="round"
          filter="url(#glow)"
          initial={{ pathLength: 0 }}
          animate={isInView ? { pathLength: 1 } : {}}
          transition={{ duration: 1.8, delay: 0.3, ease: [0.16, 1, 0.3, 1] }}
        />

        {/* Gap highlight at the end */}
        <motion.line
          x1={W}
          y1={H - (CAPITAL[CAPITAL.length - 1] / 100) * H}
          x2={W}
          y2={H - (REALIZED[REALIZED.length - 1] / 100) * H}
          stroke="var(--coral)"
          strokeWidth="2"
          strokeDasharray="3 4"
          initial={{ opacity: 0 }}
          animate={isInView ? { opacity: 1 } : {}}
          transition={{ duration: 0.6, delay: 2.2 }}
        />
      </svg>

      <motion.div
        className={styles.endLabelTop}
        initial={{ opacity: 0, x: -10 }}
        animate={isInView ? { opacity: 1, x: 0 } : {}}
        transition={{ duration: 0.5, delay: 2 }}
      >
        <span className={styles.dot} style={{ background: 'var(--violet-bright)' }} />
        Capital deployed · 100%
      </motion.div>

      <motion.div
        className={styles.endLabelBottom}
        initial={{ opacity: 0, x: -10 }}
        animate={isInView ? { opacity: 1, x: 0 } : {}}
        transition={{ duration: 0.5, delay: 2.4 }}
      >
        <span className={styles.dot} style={{ background: 'var(--mint)' }} />
        Value realized · 22.5%
      </motion.div>

      <motion.div
        className={styles.gapBadge}
        initial={{ opacity: 0, scale: 0.9 }}
        animate={isInView ? { opacity: 1, scale: 1 } : {}}
        transition={{ duration: 0.5, delay: 2.6, ease: [0.16, 1, 0.3, 1] }}
      >
        77.5% gap
      </motion.div>
    </div>
  )
}
