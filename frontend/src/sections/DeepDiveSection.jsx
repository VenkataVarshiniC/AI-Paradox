import { useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid, RadarChart, Radar, PolarGrid, PolarAngleAxis,
} from 'recharts'
import { companiesApi, simulatorApi } from '../api/client.js'
import { useFetch } from '../hooks/useFetch.js'
import { Loading, ErrorState } from '../components/States.jsx'
import Reveal from '../components/Reveal.jsx'
import styles from './DeepDiveSection.module.css'

const TIER_COLOR = {
  'High Performer': 'var(--mint)',
  Scaling:          'var(--blue)',
  Experimenting:    'var(--amber)',
  Lagging:          'var(--coral)',
}

const SCORE_FIELDS = [
  { key: 'process_redesign_score', label: 'Process redesign' },
  { key: 'exec_alignment_score',   label: 'Exec alignment' },
  { key: 'change_mgmt_score',      label: 'Change mgmt' },
  { key: 'data_quality_score',     label: 'Data quality' },
  { key: 'talent_score',           label: 'Talent' },
  { key: 'governance_score',       label: 'Governance' },
  { key: 'culture_score',          label: 'Culture' },
  { key: 'integration_depth_score',label: 'Integration' },
]

function RadarChart2({ company }) {
  const data = SCORE_FIELDS.map(f => ({
    subject: f.label,
    score: company[f.key] ?? 0,
    fullMark: 10,
  }))

  return (
    <ResponsiveContainer width="100%" height={260}>
      <RadarChart data={data} margin={{ top: 10, right: 30, bottom: 10, left: 30 }}>
        <PolarGrid stroke="var(--border-dark)" />
        <PolarAngleAxis dataKey="subject"
          tick={{ fontSize: 11, fill: 'var(--text-lo)', fontFamily: 'Inter' }} />
        <Radar name="Score" dataKey="score" stroke="var(--violet-bright)"
          fill="var(--violet)" fillOpacity={0.25} strokeWidth={2} />
      </RadarChart>
    </ResponsiveContainer>
  )
}

function ShapWaterfall({ waterfall, baseValue, prediction }) {
  if (!waterfall?.length) return (
    <div className={styles.shapEmpty}>
      Enable SHAP in the simulator request to see per-feature explanations here.
    </div>
  )

  const top8 = [...waterfall].sort((a, b) => b.abs_impact - a.abs_impact).slice(0, 8)
  const maxImpact = Math.max(...top8.map(w => w.abs_impact))

  return (
    <div className={styles.waterfall}>
      <div className={styles.wfBase}>
        Base value (dataset avg): <strong style={{ color: 'var(--text-hi)' }}>{baseValue?.toFixed(1)}%</strong>
      </div>
      {top8.map((item, i) => {
        const isPos = item.shap_value > 0
        const barW = Math.max((item.abs_impact / maxImpact) * 100, 3)
        return (
          <motion.div key={item.feature} className={styles.wfRow}
            initial={{ opacity: 0, x: -16 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.4, delay: i * 0.06 }}>
            <div className={styles.wfLabel}>{item.feature.replace(/_/g, ' ')}</div>
            <div className={styles.wfBarWrap}>
              {isPos ? (
                <>
                  <div className={styles.wfCenter} />
                  <motion.div className={styles.wfBarPos}
                    initial={{ width: 0 }}
                    animate={{ width: `${barW / 2}%` }}
                    transition={{ duration: 0.5, delay: i * 0.06 }} />
                </>
              ) : (
                <>
                  <motion.div className={styles.wfBarNeg}
                    initial={{ width: 0 }}
                    animate={{ width: `${barW / 2}%` }}
                    transition={{ duration: 0.5, delay: i * 0.06 }} />
                  <div className={styles.wfCenter} />
                </>
              )}
            </div>
            <div className={styles.wfVal}
              style={{ color: isPos ? 'var(--mint)' : 'var(--coral)' }}>
              {isPos ? '+' : ''}{item.shap_value?.toFixed(2)}
            </div>
          </motion.div>
        )
      })}
      <div className={styles.wfPrediction}>
        Final prediction:&nbsp;
        <strong style={{ color: prediction >= 0 ? 'var(--mint)' : 'var(--coral)', fontFamily: 'var(--font-mono)' }}>
          {prediction >= 0 ? '+' : ''}{prediction?.toFixed(1)}%
        </strong>
      </div>
    </div>
  )
}

export default function DeepDiveSection() {
  const [selectedId, setSelectedId] = useState(null)
  const [searchVal, setSearchVal] = useState('')
  const [shapResult, setShapResult] = useState(null)
  const [shapLoading, setShapLoading] = useState(false)

  // Load companies for search (2024 only, page 1)
  const { data: companiesData } = useFetch(
    () => companiesApi.list({ page: 1, page_size: 200, year: 2024 }),
    []
  )

  // Load selected company trajectory
  const companyCode = selectedId
    ? companiesData?.items?.find(c => c.id === selectedId)?.company_id
    : null

  const { data: trajectory, loading: trajLoad } = useFetch(
    () => companyCode ? companiesApi.trajectory(companyCode) : Promise.resolve(null),
    [companyCode]
  )

  const selectedCompany = companiesData?.items?.find(c => c.id === selectedId)

  const filtered = companiesData?.items?.filter(c =>
    !searchVal ||
    c.company_id.toLowerCase().includes(searchVal.toLowerCase()) ||
    c.industry.toLowerCase().includes(searchVal.toLowerCase()) ||
    c.capability_tier.toLowerCase().includes(searchVal.toLowerCase())
  ).slice(0, 50) || []

  const loadShap = useCallback(async (company) => {
    if (!company) return
    setShapLoading(true)
    try {
      const payload = {
        process_redesign_score: company.process_redesign_score,
        exec_alignment_score:   company.exec_alignment_score,
        change_mgmt_score:      company.change_mgmt_score,
        data_quality_score:     company.data_quality_score,
        talent_score:           company.talent_score,
        governance_score:       company.governance_score,
        culture_score:          company.culture_score,
        integration_depth_score: company.integration_depth_score,
        ai_investment_m:        company.ai_investment_m,
        pilot_count:            company.pilot_count,
        include_shap: true,
      }
      const result = await simulatorApi.predict(payload)
      setShapResult(result)
    } catch (e) {
      setShapResult(null)
    } finally {
      setShapLoading(false)
    }
  }, [])

  const handleSelect = (company) => {
    setSelectedId(company.id)
    setShapResult(null)
    loadShap(company)
  }

  const trajData = trajectory?.trajectory?.map(t => ({
    year: t.year,
    roi: t.roi_pct,
    composite: t.capability_composite,
  })) || []

  return (
    <section id="deepdive" className={styles.section}>
      <div className={styles.blob} />
      <div className={`${styles.inner} container`}>

        <Reveal>
          <span className="eyebrow" style={{ color: 'var(--blue)' }}>
            Company deep dive
          </span>
        </Reveal>

        <Reveal delay={0.1}>
          <h2 className={styles.heading}>
            Every company,<br />
            <span className="gradient-text">fully explained.</span>
          </h2>
        </Reveal>

        <Reveal delay={0.15}>
          <p className={styles.sub}>
            Select any company to see its capability radar, 3-year trajectory,
            and a SHAP waterfall breaking down exactly which factors drove its ROI up or down.
          </p>
        </Reveal>

        <Reveal delay={0.2}>
          <div className={styles.layout}>
            {/* Company selector */}
            <div className={styles.selectorPanel}>
              <input
                type="text"
                placeholder="Search by ID, industry, tier…"
                value={searchVal}
                onChange={e => setSearchVal(e.target.value)}
                className={styles.searchInput}
              />
              <div className={styles.companyList}>
                {filtered.map(c => {
                  const tc = TIER_COLOR[c.capability_tier]
                  return (
                    <button
                      key={c.id}
                      onClick={() => handleSelect(c)}
                      className={selectedId === c.id ? styles.compItemActive : styles.compItem}
                    >
                      <div className={styles.compItemTop}>
                        <span className={styles.compId}>{c.company_id}</span>
                        <span className={styles.compTier} style={{ color: tc, borderColor: tc }}>
                          {c.capability_tier}
                        </span>
                      </div>
                      <div className={styles.compItemBot}>
                        <span>{c.industry}</span>
                        <span className={styles.compRoi}
                          style={{ color: c.roi_pct >= 0 ? 'var(--mint)' : 'var(--coral)' }}>
                          {c.roi_pct >= 0 ? '+' : ''}{c.roi_pct?.toFixed(1)}%
                        </span>
                      </div>
                    </button>
                  )
                })}
                {!filtered.length && (
                  <div className={styles.noResults}>No companies match your search</div>
                )}
              </div>
            </div>

            {/* Detail panel */}
            <div className={styles.detailPanel}>
              {!selectedCompany && (
                <div className={styles.emptyState}>
                  <div className={styles.emptyIcon}>🔍</div>
                  <div className={styles.emptyText}>Select a company to see its full analysis</div>
                </div>
              )}

              {selectedCompany && (
                <AnimatePresence mode="wait">
                  <motion.div key={selectedCompany.id}
                    initial={{ opacity: 0, y: 12 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -12 }}
                    transition={{ duration: 0.35 }}>

                    {/* Header */}
                    <div className={styles.detailHeader}>
                      <div>
                        <div className={styles.detailId}>{selectedCompany.company_id}</div>
                        <div className={styles.detailMeta}>
                          {selectedCompany.industry} · {selectedCompany.company_size}
                          {selectedCompany.region && ` · ${selectedCompany.region}`}
                        </div>
                      </div>
                      <div className={styles.detailRoi}
                        style={{ color: selectedCompany.roi_pct >= 0 ? 'var(--mint)' : 'var(--coral)' }}>
                        {selectedCompany.roi_pct >= 0 ? '+' : ''}{selectedCompany.roi_pct?.toFixed(1)}%
                        <div className={styles.detailRoiLabel}>ROI 2024</div>
                      </div>
                    </div>

                    {/* Tier + engineered features */}
                    <div className={styles.metaRow}>
                      <div className={styles.metaChip}
                        style={{ color: TIER_COLOR[selectedCompany.capability_tier], borderColor: TIER_COLOR[selectedCompany.capability_tier] }}>
                        {selectedCompany.capability_tier}
                      </div>
                      {selectedCompany.capability_composite && (
                        <div className={styles.metaChip}>
                          Composite {selectedCompany.capability_composite?.toFixed(2)}/10
                        </div>
                      )}
                      {selectedCompany.synergy_index && (
                        <div className={styles.metaChip}>
                          Synergy {selectedCompany.synergy_index?.toFixed(2)}
                        </div>
                      )}
                      {selectedCompany.org_readiness_score && (
                        <div className={styles.metaChip}>
                          Org readiness {selectedCompany.org_readiness_score?.toFixed(2)}
                        </div>
                      )}
                    </div>

                    <div className={styles.detailGrid}>
                      {/* Radar chart */}
                      <div className={styles.card}>
                        <div className={styles.cardTitle}>Capability radar</div>
                        <RadarChart2 company={selectedCompany} />
                      </div>

                      {/* Score bars */}
                      <div className={styles.card}>
                        <div className={styles.cardTitle}>Score breakdown</div>
                        <div className={styles.scoreList}>
                          {SCORE_FIELDS.map(f => (
                            <div key={f.key} className={styles.scoreRow}>
                              <div className={styles.scoreLabel}>{f.label}</div>
                              <div className={styles.scoreTrack}>
                                <motion.div className={styles.scoreFill}
                                  style={{
                                    width: `${(selectedCompany[f.key] / 10) * 100}%`,
                                    background: selectedCompany[f.key] >= 7
                                      ? 'var(--mint)'
                                      : selectedCompany[f.key] >= 5
                                      ? 'var(--violet)'
                                      : 'var(--coral)',
                                  }}
                                  initial={{ width: 0 }}
                                  animate={{ width: `${(selectedCompany[f.key] / 10) * 100}%` }}
                                  transition={{ duration: 0.6 }} />
                              </div>
                              <div className={styles.scoreVal}>
                                {selectedCompany[f.key]?.toFixed(1)}
                              </div>
                            </div>
                          ))}
                          <div className={styles.scoreRow} style={{ marginTop: 8, paddingTop: 8, borderTop: '1px solid var(--border-dark)' }}>
                            <div className={styles.scoreLabel}>Investment</div>
                            <div className={styles.scoreVal} style={{ color: 'var(--text-lo)' }}>
                              ${selectedCompany.ai_investment_m?.toFixed(1)}M · {selectedCompany.pilot_count} pilots
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* 3-year trajectory */}
                    {trajLoad && <div className={styles.card}><Loading label="Loading trajectory…" /></div>}
                    {trajData.length > 0 && (
                      <div className={styles.card}>
                        <div className={styles.cardTitle}>3-year trajectory</div>
                        <ResponsiveContainer width="100%" height={180}>
                          <LineChart data={trajData} margin={{ left: 0, right: 24, top: 8, bottom: 4 }}>
                            <CartesianGrid stroke="var(--border-dark)" strokeDasharray="4 6" />
                            <XAxis dataKey="year" tick={{ fontSize: 11, fill: 'var(--text-lo)', fontFamily: 'JetBrains Mono' }} axisLine={false} tickLine={false} />
                            <YAxis yAxisId="roi" orientation="right"
                              tick={{ fontSize: 11, fill: 'var(--text-lo)', fontFamily: 'JetBrains Mono' }}
                              tickFormatter={v => `${v}%`} axisLine={false} tickLine={false} />
                            <YAxis yAxisId="comp" domain={[0, 10]} orientation="left"
                              tick={{ fontSize: 11, fill: 'var(--text-lo)' }} axisLine={false} tickLine={false} />
                            <Tooltip contentStyle={{ background: 'var(--void-card)', border: '1px solid var(--border-dark)', borderRadius: 8, fontSize: 12 }} />
                            <Line yAxisId="roi" type="monotone" dataKey="roi" name="ROI %"
                              stroke="var(--mint)" strokeWidth={2.5} dot={{ fill: 'var(--mint)', r: 5 }} />
                            <Line yAxisId="comp" type="monotone" dataKey="composite" name="Capability"
                              stroke="var(--violet-bright)" strokeWidth={2} strokeDasharray="5 3" dot={{ fill: 'var(--violet-bright)', r: 4 }} />
                          </LineChart>
                        </ResponsiveContainer>
                      </div>
                    )}

                    {/* SHAP waterfall */}
                    <div className={styles.card}>
                      <div className={styles.cardTitle}>
                        SHAP waterfall — what drove this company's ROI
                        {shapLoading && <span className={styles.shapLoading}> computing…</span>}
                      </div>
                      {shapResult?.shap_waterfall ? (
                        <ShapWaterfall
                          waterfall={shapResult.shap_waterfall}
                          baseValue={shapResult.shap_waterfall?.[0]?.shap_value != null
                            ? shapResult.predicted_roi - shapResult.shap_waterfall.reduce((s, w) => s + w.shap_value, 0)
                            : 22}
                          prediction={shapResult.predicted_roi}
                        />
                      ) : !shapLoading ? (
                        <div className={styles.shapEmpty}>
                          SHAP explanation will appear here. Ensure <code>shap</code> is installed and the seed pipeline has been run.
                        </div>
                      ) : (
                        <Loading label="Computing SHAP values…" />
                      )}
                    </div>
                  </motion.div>
                </AnimatePresence>
              )}
            </div>
          </div>
        </Reveal>
      </div>
    </section>
  )
}
