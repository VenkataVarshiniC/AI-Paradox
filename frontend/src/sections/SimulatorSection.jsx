import { useState, useCallback, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { simulatorApi } from '../api/client.js'
import Reveal from '../components/Reveal.jsx'
import styles from './SimulatorSection.module.css'

const SLIDERS = [
  { key: 'process_redesign_score', label: 'Process redesign', max: 10, step: 0.1, impact: 'high' },
  { key: 'exec_alignment_score', label: 'Executive alignment', max: 10, step: 0.1, impact: 'high' },
  { key: 'change_mgmt_score', label: 'Change management', max: 10, step: 0.1, impact: 'med' },
  { key: 'data_quality_score', label: 'Data quality', max: 10, step: 0.1, impact: 'med' },
  { key: 'talent_score', label: 'Talent & AI skills', max: 10, step: 0.1, impact: 'med' },
  { key: 'governance_score', label: 'AI governance', max: 10, step: 0.1, impact: 'low' },
  { key: 'culture_score', label: 'Culture readiness', max: 10, step: 0.1, impact: 'low' },
  { key: 'integration_depth_score', label: 'Integration depth', max: 10, step: 0.1, impact: 'low' },
  { key: 'ai_investment_m', label: 'Investment ($M)', max: 50, step: 0.5, impact: 'none' },
  { key: 'pilot_count', label: 'AI pilots running', max: 20, step: 1, isInt: true, impact: 'none' },
]

const DEFAULTS = {
  process_redesign_score: 5, exec_alignment_score: 5,
  change_mgmt_score: 5, data_quality_score: 5, talent_score: 5,
  governance_score: 5, culture_score: 5, integration_depth_score: 5,
  ai_investment_m: 5, pilot_count: 5,
}

const TIER_CONFIG = {
  Lagging: { color: 'var(--coral)', bg: 'rgba(255,77,109,0.1)', border: 'rgba(255,77,109,0.3)' },
  Experimenting: { color: 'var(--amber)', bg: 'rgba(255,182,39,0.1)', border: 'rgba(255,182,39,0.3)' },
  Scaling: { color: 'var(--blue)', bg: 'rgba(77,159,255,0.1)', border: 'rgba(77,159,255,0.3)' },
  'High Performer': { color: 'var(--mint)', bg: 'rgba(0,224,164,0.1)', border: 'rgba(0,224,164,0.3)' },
}

const IMPACT_COLOR = { high: 'var(--violet-bright)', med: 'var(--blue)', low: 'var(--text-lo)', none: 'rgba(250,250,250,0.18)' }

export default function SimulatorSection() {
  const [values, setValues] = useState(DEFAULTS)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const debounceRef = useRef(null)
  const hasRunRef = useRef(false)

  const runPrediction = useCallback((vals) => {
    setLoading(true)
    simulatorApi.predict(vals)
      .then(r => setResult(r))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  // Run once on mount
  if (!hasRunRef.current) {
    hasRunRef.current = true
    setTimeout(() => runPrediction(DEFAULTS), 600)
  }

  const update = (key, raw, isInt) => {
    const val = isInt ? parseInt(raw, 10) : parseFloat(raw)
    const next = { ...values, [key]: val }
    setValues(next)
    clearTimeout(debounceRef.current)
    debounceRef.current = setTimeout(() => runPrediction(next), 200)
  }

  const tier = result?.predicted_tier || 'Experimenting'
  const tc = TIER_CONFIG[tier] || TIER_CONFIG.Experimenting
  const roi = result?.predicted_roi ?? 0
  const roiColor = roi >= 0 ? 'var(--mint)' : 'var(--coral)'

  return (
    <section id="simulator" className={styles.section}>
      <div className={styles.blob} />
      <div className={`${styles.inner} container`}>

        <Reveal>
          <span className="eyebrow" style={{ color: 'var(--mint)' }}>
            The instrument
          </span>
        </Reveal>

        <Reveal delay={0.1}>
          <h2 className={styles.heading}>
            Model your own<br />
            <span className="gradient-text">AI return</span>
          </h2>
        </Reveal>

        <Reveal delay={0.15}>
          <p className={styles.sub}>
            Adjust your organization's capability scores. The model predicts ROI and tier in real-time
            — and tells you exactly which lever to pull first.
          </p>
        </Reveal>

        <Reveal delay={0.2}>
          <div className={styles.layout}>
            {/* Sliders */}
            <div className={styles.slidersCard}>
              <div className={styles.sliderGroups}>
                {SLIDERS.map((s) => (
                  <div className={styles.sliderRow} key={s.key}>
                    <div className={styles.sliderMeta}>
                      <span className={styles.sliderLabel}>{s.label}</span>
                      <div className={styles.sliderRight}>
                        <span
                          className={styles.impactDot}
                          style={{ background: IMPACT_COLOR[s.impact] }}
                          title={`Impact: ${s.impact}`}
                        />
                        <span className={styles.sliderVal} style={{ color: IMPACT_COLOR[s.impact] === 'var(--violet-bright)' ? 'var(--violet-bright)' : 'var(--text-mid)' }}>
                          {s.isInt ? values[s.key] : values[s.key].toFixed(1)}
                        </span>
                      </div>
                    </div>
                    <div className={styles.sliderWrap}>
                      <input
                        type="range"
                        min={s.key === 'pilot_count' ? 1 : 0}
                        max={s.max}
                        step={s.step}
                        value={values[s.key]}
                        onChange={(e) => update(s.key, e.target.value, s.isInt)}
                        className={styles.slider}
                        style={{ '--pct': `${(values[s.key] / s.max) * 100}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
              <div className={styles.impactLegend}>
                <span style={{ color: 'var(--violet-bright)' }}>● High</span>
                <span style={{ color: 'var(--blue)' }}>● Med</span>
                <span style={{ color: 'var(--text-lo)' }}>● Low</span>
                <span style={{ color: 'rgba(250,250,250,0.2)' }}>● Negligible</span>
                <span style={{ color: 'var(--text-lo)', marginLeft: 4 }}>ROI impact</span>
              </div>
            </div>

            {/* Result panel */}
            <div className={styles.resultCol}>
              <div className={styles.resultCard} style={{ borderColor: tc.border }}>
                <div className={styles.resultHead}>Predicted ROI</div>

                <AnimatePresence mode="wait">
                  <motion.div
                    key={Math.round(roi)}
                    className={styles.roiBig}
                    style={{ color: roiColor }}
                    initial={{ opacity: 0, y: 10, scale: 0.96 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: -10 }}
                    transition={{ duration: 0.3, ease: [0.16, 1, 0.3, 1] }}
                  >
                    {roi >= 0 ? '+' : ''}{roi.toFixed(1)}%
                  </motion.div>
                </AnimatePresence>

                {loading && (
                  <div className={styles.loadingDots}>
                    {[0, 1, 2].map(i => (
                      <motion.span
                        key={i}
                        className={styles.dot}
                        animate={{ opacity: [0.2, 1, 0.2] }}
                        transition={{ duration: 1, repeat: Infinity, delay: i * 0.2 }}
                      />
                    ))}
                  </div>
                )}

                <div className={styles.tierBadge} style={{ background: tc.bg, borderColor: tc.border, color: tc.color }}>
                  {tier}
                </div>

                {result?.recommendation && (
                  <p className={styles.recommendation}>{result.recommendation}</p>
                )}
              </div>

              {/* Gap analysis */}
              {result?.gap_analysis?.length > 0 && (
                <div className={styles.gapCard}>
                  <div className={styles.gapHead}>Top improvement levers</div>
                  {result.gap_analysis.slice(0, 3).map((g, i) => (
                    <div className={styles.gapRow} key={g.feature}>
                      <div className={styles.gapRank}>#{i + 1}</div>
                      <div className={styles.gapInfo}>
                        <div className={styles.gapLabel}>{g.label}</div>
                        <div className={styles.gapScore}>Current: {g.current_score}/10</div>
                      </div>
                      <div className={styles.gapUplift}>+{g.roi_uplift_if_maxed}%</div>
                    </div>
                  ))}
                </div>
              )}

              {/* Benchmark comparison */}
              {result?.benchmark && (
                <div className={styles.benchCard}>
                  <div className={styles.gapHead}>vs High Performer avg</div>
                  {[
                    ['Process redesign', values.process_redesign_score, result.benchmark.avg_process_redesign],
                    ['Exec alignment', values.exec_alignment_score, result.benchmark.avg_exec_alignment],
                    ['Change mgmt', values.change_mgmt_score, result.benchmark.avg_change_mgmt],
                    ['Data quality', values.data_quality_score, result.benchmark.avg_data_quality],
                  ].map(([label, you, bench]) => (
                    <div className={styles.benchRow} key={label}>
                      <div className={styles.benchLabel}>{label}</div>
                      <div className={styles.benchBars}>
                        <div className={styles.benchTrack}>
                          <motion.div
                            className={styles.benchYou}
                            animate={{ width: `${(you / 10) * 100}%` }}
                            transition={{ duration: 0.3 }}
                          />
                        </div>
                        <div className={styles.benchTrack}>
                          <div className={styles.benchHp} style={{ width: `${(bench / 10) * 100}%` }} />
                        </div>
                      </div>
                      <div className={styles.benchNums}>
                        <span style={{ color: 'var(--violet-bright)' }}>{you.toFixed(1)}</span>
                        <span style={{ color: 'var(--text-lo)' }}> / {bench.toFixed(1)}</span>
                      </div>
                    </div>
                  ))}
                  <div className={styles.benchLegend}>
                    <span><span style={{ color: 'var(--violet-bright)' }}>━</span> You</span>
                    <span><span style={{ color: 'var(--mint)' }}>━</span> High Performer avg</span>
                  </div>
                </div>
              )}
            </div>
          </div>
        </Reveal>
      </div>
    </section>
  )
}
