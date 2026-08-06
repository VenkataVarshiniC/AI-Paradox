import { useRef } from 'react'
import { motion, useInView } from 'framer-motion'
import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid, Legend, AreaChart, Area,
  BarChart, Bar, Cell,
} from 'recharts'
import { analyticsApi } from '../api/client.js'
import { useFetch } from '../hooks/useFetch.js'
import { Loading, ErrorState } from '../components/States.jsx'
import Reveal from '../components/Reveal.jsx'
import styles from './CausalSection.module.css'

const TREATMENT_LABELS = {
  process_redesign_score: 'Process redesign',
  exec_alignment_score:   'Executive alignment',
  change_mgmt_score:      'Change management',
  data_quality_score:     'Data quality',
}

const NODE_COLORS = {
  capability: 'var(--violet)',
  input:      'var(--amber)',
  latent:     'var(--blue)',
  outcome:    'var(--mint)',
}

function ATECard({ effect, index }) {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-10%' })
  const isPos = effect.ate > 0

  return (
    <motion.div ref={ref} className={styles.ateCard}
      initial={{ opacity: 0, y: 20 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.5, delay: index * 0.1 }}>
      <div className={styles.ateLabel}>{TREATMENT_LABELS[effect.treatment] || effect.treatment}</div>
      <div className={styles.ateValue} style={{ color: isPos ? 'var(--mint)' : 'var(--coral)' }}>
        {isPos ? '+' : ''}{effect.ate?.toFixed(2)}%
      </div>
      <div className={styles.ateCI}>
        95% CI [{effect.ci_lower_95?.toFixed(1)}%, {effect.ci_upper_95?.toFixed(1)}%]
      </div>
      <div className={styles.ateDelta}>per +1 point increase</div>
      <div className={styles.ateMethod}>{effect.method}</div>
    </motion.div>
  )
}

export default function CausalSection() {
  const { data: ates,   loading: atesLoad,   error: atesErr   } = useFetch(() => analyticsApi.causalEffects(), [])
  const { data: dag,    loading: dagLoad,    error: dagErr    } = useFetch(() => analyticsApi.causalDag(), [])
  const { data: trends, loading: trendsLoad, error: trendsErr } = useFetch(() => analyticsApi.yearlyTrends(), [])
  const { data: dist,   loading: distLoad                      } = useFetch(() => analyticsApi.roiDistribution(25), [])

  // Build trend chart data
  const trendData = trends?.years?.map((y, i) => ({
    year: y,
    avgROI:       trends.avg_roi?.[i],
    avgComposite: trends.avg_composite?.[i],
    avgProcess:   trends.avg_process?.[i],
    avgExec:      trends.avg_exec?.[i],
  })) || []

  // Build ROI distribution histogram
  const distData = dist?.bins?.slice(0, -1).map((b, i) => ({
    bin: `${Math.round(b)}`,
    count: dist.counts?.[i] || 0,
  })) || []

  return (
    <section id="causal" className={styles.section}>
      <div className={styles.blobLeft} />
      <div className={`${styles.inner} container`}>

        <Reveal>
          <span className="eyebrow" style={{ color: 'var(--amber)' }}>
            Causal inference
          </span>
        </Reveal>

        <Reveal delay={0.1}>
          <h2 className={styles.heading}>
            Correlation isn't enough.<br />
            <span className="gradient-text">We measure causation.</span>
          </h2>
        </Reveal>

        <Reveal delay={0.15}>
          <p className={styles.sub}>
            Using DoWhy's backdoor adjustment on a hand-coded causal DAG, we estimate
            Average Treatment Effects — what actually <em>causes</em> ROI to move,
            controlling for all confounders.
          </p>
        </Reveal>

        {/* ── ATEs ── */}
        <div className={styles.ateSection}>
          <Reveal delay={0.2}>
            <div className={styles.sectionLabel}>
              Average Treatment Effects — causal impact of +1 point increase
            </div>
          </Reveal>
          {atesLoad && <Loading label="Estimating causal effects…" />}
          {atesErr  && <ErrorState message="DoWhy causal effects not computed. Install dowhy and rerun seed." />}
          {ates?.effects && (
            <div className={styles.ateGrid}>
              {ates.effects.map((e, i) => <ATECard key={e.treatment} effect={e} index={i} />)}
            </div>
          )}
        </div>

        {/* ── Causal DAG ── */}
        <Reveal delay={0.25}>
          <div className={styles.card}>
            <div className={styles.cardHead}>
              <span className={styles.cardTitle}>Causal DAG — the assumed data-generating structure</span>
              <span className={styles.cardSub}>
                Edges encode our domain knowledge about how capability factors causally influence ROI.
                DoWhy uses this graph to find valid adjustment sets.
              </span>
            </div>
            {dagLoad && <Loading label="Loading causal graph…" />}
            {dag && (
              <div className={styles.dagWrap}>
                <div className={styles.dagLegend}>
                  {Object.entries(NODE_COLORS).map(([type, color]) => (
                    <div key={type} className={styles.dagLegItem}>
                      <span className={styles.dagLegDot} style={{ background: color }} />
                      {type}
                    </div>
                  ))}
                </div>
                <div className={styles.dagNodes}>
                  {dag.nodes?.map(node => (
                    <div key={node.id} className={styles.dagNode}
                      style={{ borderColor: NODE_COLORS[node.type] || 'var(--border-dark)', color: NODE_COLORS[node.type] }}>
                      {node.label}
                    </div>
                  ))}
                </div>
                <div className={styles.dagEdges}>
                  {dag.edges?.map((e, i) => (
                    <div key={i} className={styles.dagEdge}>
                      <span className={styles.dagFrom}>{e.from.replace(/_/g,' ')}</span>
                      <span className={styles.dagArrow}>
                        {e.label && <span className={styles.dagEdgeLabel}>{e.label}</span>}
                        →
                      </span>
                      <span className={styles.dagTo}>{e.to.replace(/_/g,' ')}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </Reveal>

        {/* ── Yearly trends + ROI distribution ── */}
        <div className={styles.twoCol}>
          <Reveal delay={0.3}>
            <div className={styles.card}>
              <div className={styles.cardHead}>
                <span className={styles.cardTitle}>Capability & ROI trends 2022–2024</span>
                <span className={styles.cardSub}>Year-over-year maturity progression across 1,500 companies</span>
              </div>
              {trendsLoad && <Loading />}
              {trendsErr  && <ErrorState message={trendsErr} />}
              {trendData.length > 0 && (
                <ResponsiveContainer width="100%" height={220}>
                  <LineChart data={trendData} margin={{ left: 0, right: 16, top: 8, bottom: 4 }}>
                    <CartesianGrid stroke="var(--border-dark)" strokeDasharray="4 6" />
                    <XAxis dataKey="year" tick={{ fontSize: 11, fill: 'var(--text-lo)', fontFamily: 'JetBrains Mono' }} axisLine={false} tickLine={false} />
                    <YAxis yAxisId="roi" orientation="right" tick={{ fontSize: 11, fill: 'var(--text-lo)', fontFamily: 'JetBrains Mono' }} tickFormatter={v => `${v}%`} axisLine={false} tickLine={false} />
                    <YAxis yAxisId="comp" orientation="left" domain={[0, 10]} tick={{ fontSize: 11, fill: 'var(--text-lo)', fontFamily: 'JetBrains Mono' }} axisLine={false} tickLine={false} />
                    <Tooltip contentStyle={{ background: 'var(--void-card)', border: '1px solid var(--border-dark)', borderRadius: 8, fontFamily: 'Inter', fontSize: 12 }} />
                    <Legend wrapperStyle={{ fontSize: 12, color: 'var(--text-lo)' }} />
                    <Line yAxisId="roi" type="monotone" dataKey="avgROI" name="Avg ROI %" stroke="var(--mint)" strokeWidth={2.5} dot={{ fill: 'var(--mint)', r: 4 }} />
                    <Line yAxisId="comp" type="monotone" dataKey="avgComposite" name="Avg Capability" stroke="var(--violet-bright)" strokeWidth={2.5} dot={{ fill: 'var(--violet-bright)', r: 4 }} />
                    <Line yAxisId="comp" type="monotone" dataKey="avgProcess" name="Avg Process" stroke="var(--amber)" strokeWidth={1.5} strokeDasharray="4 3" dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </div>
          </Reveal>

          <Reveal delay={0.35}>
            <div className={styles.card}>
              <div className={styles.cardHead}>
                <span className={styles.cardTitle}>ROI distribution — 2024 cohort</span>
                <span className={styles.cardSub}>
                  {dist && `Mean ${dist.mean}% · Median ${dist.median}% · ${dist.pct_negative}% negative · ${dist.pct_above_50}% above 50%`}
                </span>
              </div>
              {distLoad && <Loading />}
              {distData.length > 0 && (
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={distData} margin={{ left: 0, right: 8, top: 8, bottom: 4 }}>
                    <CartesianGrid stroke="var(--border-dark)" strokeDasharray="4 6" vertical={false} />
                    <XAxis dataKey="bin" tick={{ fontSize: 9, fill: 'var(--text-lo)', fontFamily: 'JetBrains Mono' }} axisLine={false} tickLine={false} interval={4} />
                    <YAxis tick={{ fontSize: 11, fill: 'var(--text-lo)' }} axisLine={false} tickLine={false} />
                    <Tooltip contentStyle={{ background: 'var(--void-card)', border: '1px solid var(--border-dark)', borderRadius: 8, fontSize: 12, fontFamily: 'Inter' }} />
                    <Bar dataKey="count" name="Companies" radius={[2, 2, 0, 0]}>
                      {distData.map((d, i) => (
                        <motion.rect key={i} />
                      ))}
                      {distData.map((d) => {
                        const val = parseFloat(d.bin)
                        return (
                          <Cell key={d.bin}
                            fill={val < 0 ? 'var(--coral)' : val > 80 ? 'var(--mint)' : 'var(--violet)'}
                            fillOpacity={0.8} />
                        )
                      })}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              )}
            </div>
          </Reveal>
        </div>

        {/* ── Causal vs correlation callout ── */}
        <Reveal delay={0.4}>
          <div className={styles.calloutBar}>
            <div className={styles.calloutItem}>
              <div className={styles.calloutNum} style={{ color: 'var(--coral)' }}>≠</div>
              <div>
                <div className={styles.calloutTitle}>Correlation isn't causation</div>
                <div className={styles.calloutText}>
                  Companies with high AI investment <em>also</em> tend to have better talent and governance.
                  Simple regression conflates these. Backdoor adjustment controls for these confounders.
                </div>
              </div>
            </div>
            <div className={styles.calloutItem}>
              <div className={styles.calloutNum} style={{ color: 'var(--mint)' }}>✓</div>
              <div>
                <div className={styles.calloutTitle}>DoWhy backdoor criterion</div>
                <div className={styles.calloutText}>
                  Our causal DAG identifies valid adjustment sets. The ATE estimates the effect of
                  intervening on a variable (do-calculus), not merely conditioning on it.
                </div>
              </div>
            </div>
          </div>
        </Reveal>
      </div>
    </section>
  )
}
