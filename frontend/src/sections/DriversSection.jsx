import { useState, useRef } from 'react'
import { motion, useInView } from 'framer-motion'
import {
  ScatterChart, Scatter, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid, Cell,
  BarChart, Bar, LabelList,
} from 'recharts'
import { analyticsApi } from '../api/client.js'
import { useFetch } from '../hooks/useFetch.js'
import { Loading, ErrorState } from '../components/States.jsx'
import Reveal from '../components/Reveal.jsx'
import AnimatedNumber from '../components/AnimatedNumber.jsx'
import styles from './DriversSection.module.css'

const TIER_COLOR = {
  Lagging: '#FF4D6D',
  Experimenting: '#FFB627',
  Scaling: '#4D9FFF',
  'High Performer': '#00E0A4',
}

const SCATTER_AXES = [
  { key: 'process_redesign_score', label: 'Process redesign' },
  { key: 'exec_alignment_score', label: 'Exec alignment' },
  { key: 'ai_investment_m', label: 'Investment ($M)' },
  { key: 'data_quality_score', label: 'Data quality' },
  { key: 'change_mgmt_score', label: 'Change mgmt' },
]

function FeatureBar({ feature, importance, index, maxImportance }) {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-10%' })
  const isLow = feature === 'ai_investment_m' || feature === 'pilot_count'

  return (
    <div className={styles.featureRow} ref={ref}>
      <div className={styles.featureLabel}>{feature}</div>
      <div className={styles.featureTrack}>
        <motion.div
          className={styles.featureFill}
          style={{ background: isLow ? 'var(--text-lo)' : 'var(--violet)' }}
          initial={{ width: 0 }}
          animate={inView ? { width: `${(importance / maxImportance) * 100}%` } : {}}
          transition={{ duration: 0.8, delay: index * 0.07, ease: [0.16, 1, 0.3, 1] }}
        />
      </div>
      <div className={styles.featurePct}>{importance.toFixed(1)}%</div>
    </div>
  )
}

const FEATURE_LABELS = {
  process_redesign_score: 'Process redesign quality',
  exec_alignment_score: 'Executive alignment',
  change_mgmt_score: 'Change management',
  data_quality_score: 'Data quality',
  talent_score: 'Talent & AI skills',
  governance_score: 'AI governance',
  culture_score: 'Culture score',
  integration_depth_score: 'Integration depth',
  ai_investment_m: 'Investment amount ($M)',
  pilot_count: 'Number of pilots',
}

export default function DriversSection() {
  const [xAxis, setXAxis] = useState('process_redesign_score')
  const { data, loading, error, reload } = useFetch(() => analyticsApi.overview(), [])
  const { data: scatter, loading: scatterLoading } = useFetch(
    () => analyticsApi.scatter(xAxis), [xAxis]
  )

  const labeledFeatures = data?.feature_importance?.map(f => ({
    ...f,
    label: FEATURE_LABELS[f.feature] || f.feature,
  })) || []

  const maxImp = labeledFeatures[0]?.importance || 30

  return (
    <section id="drivers" className={styles.section}>
      <div className={`${styles.inner} container`}>

        <Reveal>
          <span className="eyebrow" style={{ color: 'var(--violet-bright)' }}>
            What actually drives ROI
          </span>
        </Reveal>

        <Reveal delay={0.1}>
          <h2 className={styles.heading}>
            Investment explains <span className="gradient-text">&lt;1%</span><br />
            of the variance.
          </h2>
        </Reveal>

        <Reveal delay={0.15}>
          <p className={styles.sub}>
            A Gradient Boosting model trained on 500 companies isolates the real levers.
            Two signals dominate everything else combined.
          </p>
        </Reveal>

        {loading && <Loading label="Running feature analysis…" />}
        {error && <ErrorState message={error} onRetry={reload} />}

        {data && (
          <>
            <div className={styles.twoCol}>
              {/* Feature importance */}
              <Reveal delay={0.2}>
                <div className={styles.card}>
                  <div className={styles.cardHead}>
                    <span className={styles.cardTitle}>Feature importance</span>
                    <span className={styles.cardSub}>Share of ROI variance explained</span>
                  </div>
                  <div className={styles.featureList}>
                    {labeledFeatures.map((f, i) => (
                      <FeatureBar
                        key={f.feature}
                        feature={f.label}
                        importance={f.importance}
                        index={i}
                        maxImportance={maxImp}
                      />
                    ))}
                  </div>
                  <div className={styles.callout}>
                    Process redesign + exec alignment = <strong style={{ color: 'var(--mint)' }}>58%</strong> of all ROI variance.
                    Investment dollars = <strong style={{ color: 'var(--coral)' }}>0.6%</strong>.
                  </div>
                </div>
              </Reveal>

              {/* Tier ROI summary */}
              <Reveal delay={0.3}>
                <div className={styles.card}>
                  <div className={styles.cardHead}>
                    <span className={styles.cardTitle}>ROI by capability tier</span>
                    <span className={styles.cardSub}>Average realized return</span>
                  </div>
                  <div className={styles.tierGrid}>
                    {data.tier_stats
                      .sort((a, b) => {
                        const ord = ['Lagging','Experimenting','Scaling','High Performer']
                        return ord.indexOf(a.capability_tier) - ord.indexOf(b.capability_tier)
                      })
                      .map((t) => (
                        <div key={t.capability_tier} className={styles.tierCard}>
                          <div className={styles.tierDot} style={{ background: TIER_COLOR[t.capability_tier] }} />
                          <div className={styles.tierName}>{t.capability_tier}</div>
                          <div
                            className={styles.tierRoi}
                            style={{ color: t.avg_roi >= 0 ? 'var(--mint)' : 'var(--coral)' }}
                          >
                            {t.avg_roi >= 0 ? '+' : ''}{t.avg_roi.toFixed(1)}%
                          </div>
                          <div className={styles.tierCount}>{t.count} cos · {t.pct_of_total?.toFixed(0) ?? '?'}%</div>
                        </div>
                      ))}
                  </div>

                  {/* Industry bar chart */}
                  <div className={styles.cardTitle} style={{ margin: '28px 0 12px' }}>ROI by industry</div>
                  <ResponsiveContainer width="100%" height={180}>
                    <BarChart
                      data={[...data.industry_stats].sort((a,b) => b.avg_roi - a.avg_roi)}
                      layout="vertical"
                      margin={{ left: 4, right: 40, top: 0, bottom: 0 }}
                    >
                      <XAxis type="number" hide />
                      <YAxis
                        dataKey="industry" type="category" width={148}
                        tick={{ fontSize: 11, fill: 'var(--text-lo)', fontFamily: 'Inter' }}
                        axisLine={false} tickLine={false}
                      />
                      <Tooltip
                        formatter={(v) => [`${v.toFixed(1)}%`, 'Avg ROI']}
                        contentStyle={{ background: 'var(--void-card)', border: '1px solid var(--border-dark)', borderRadius: 8, fontSize: 12, fontFamily: 'Inter' }}
                        labelStyle={{ color: 'var(--text-hi)' }}
                      />
                      <Bar dataKey="avg_roi" radius={[0, 4, 4, 0]} barSize={11}>
                        {data.industry_stats.map((entry) => (
                          <Cell key={entry.industry} fill={entry.avg_roi > 25 ? 'var(--mint)' : entry.avg_roi > 15 ? 'var(--violet)' : 'var(--amber)'} />
                        ))}
                        <LabelList dataKey="avg_roi" position="right" formatter={(v) => `${v.toFixed(1)}%`} style={{ fill: 'var(--text-lo)', fontSize: 10, fontFamily: 'JetBrains Mono' }} />
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Reveal>
            </div>

            {/* Scatter plot */}
            <Reveal delay={0.35}>
              <div className={`${styles.card} ${styles.scatterCard}`}>
                <div className={styles.cardHead}>
                  <span className={styles.cardTitle}>Explore the relationship</span>
                  <span className={styles.cardSub}>Select a factor to plot against ROI</span>
                </div>
                <div className={styles.axisPicker}>
                  {SCATTER_AXES.map((a) => (
                    <button
                      key={a.key}
                      onClick={() => setXAxis(a.key)}
                      className={xAxis === a.key ? styles.axisActive : styles.axisBtn}
                    >
                      {a.label}
                    </button>
                  ))}
                </div>
                {scatterLoading
                  ? <Loading label="Plotting…" />
                  : scatter && (
                    <ResponsiveContainer width="100%" height={320}>
                      <ScatterChart margin={{ top: 16, right: 24, bottom: 24, left: 8 }}>
                        <CartesianGrid stroke="var(--border-dark)" strokeDasharray="4 6" />
                        <XAxis
                          type="number" dataKey="x"
                          tick={{ fontSize: 11, fill: 'var(--text-lo)', fontFamily: 'JetBrains Mono' }}
                          axisLine={false} tickLine={false}
                          label={{ value: SCATTER_AXES.find(a => a.key === xAxis)?.label, position: 'insideBottom', offset: -12, fontSize: 12, fill: 'var(--text-lo)' }}
                        />
                        <YAxis
                          type="number" dataKey="y"
                          tick={{ fontSize: 11, fill: 'var(--text-lo)', fontFamily: 'JetBrains Mono' }}
                          tickFormatter={v => `${v}%`}
                          axisLine={false} tickLine={false}
                          label={{ value: 'ROI %', angle: -90, position: 'insideLeft', fontSize: 12, fill: 'var(--text-lo)' }}
                        />
                        <Tooltip
                          cursor={{ stroke: 'var(--border-dark)', strokeDasharray: '3 3' }}
                          content={({ payload }) => {
                            if (!payload?.length) return null
                            const p = payload[0].payload
                            return (
                              <div style={{ background: 'var(--void-card)', border: '1px solid var(--border-dark)', borderRadius: 10, padding: '10px 14px', fontFamily: 'Inter', fontSize: 12 }}>
                                <strong style={{ color: 'var(--text-hi)' }}>{p.company_id}</strong>
                                <br /><span style={{ color: 'var(--text-lo)' }}>{p.industry}</span>
                                <br /><span style={{ color: TIER_COLOR[p.tier] }}>● {p.tier}</span>
                                <br /><span style={{ color: 'var(--text-mid)' }}>ROI: </span>
                                <span style={{ color: p.roi_pct >= 0 ? 'var(--mint)' : 'var(--coral)', fontFamily: 'JetBrains Mono', fontWeight: 600 }}>
                                  {p.roi_pct >= 0 ? '+' : ''}{p.roi_pct.toFixed(1)}%
                                </span>
                              </div>
                            )
                          }}
                        />
                        {Object.keys(TIER_COLOR).map(tier => (
                          <Scatter
                            key={tier}
                            data={scatter.points.filter(p => p.tier === tier)}
                            fill={TIER_COLOR[tier]}
                            fillOpacity={0.75}
                            r={4.5}
                          />
                        ))}
                      </ScatterChart>
                    </ResponsiveContainer>
                  )
                }
                <div className={styles.legend}>
                  {Object.entries(TIER_COLOR).map(([tier, color]) => (
                    <div key={tier} className={styles.legendItem}>
                      <span className={styles.legendDot} style={{ background: color }} />
                      {tier}
                    </div>
                  ))}
                </div>
              </div>
            </Reveal>
          </>
        )}
      </div>
    </section>
  )
}
