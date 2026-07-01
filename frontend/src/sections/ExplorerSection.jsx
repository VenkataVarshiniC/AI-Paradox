import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { companiesApi } from '../api/client.js'
import { useFetch } from '../hooks/useFetch.js'
import { Loading, ErrorState } from '../components/States.jsx'
import Reveal from '../components/Reveal.jsx'
import styles from './ExplorerSection.module.css'

const TIERS = ['All', 'Lagging', 'Experimenting', 'Scaling', 'High Performer']

const TIER_STYLE = {
  Lagging: { color: '#FF4D6D', bg: 'rgba(255,77,109,0.12)' },
  Experimenting: { color: '#FFB627', bg: 'rgba(255,182,39,0.12)' },
  Scaling: { color: '#4D9FFF', bg: 'rgba(77,159,255,0.12)' },
  'High Performer': { color: '#00E0A4', bg: 'rgba(0,224,164,0.12)' },
}

const SORT_OPTIONS = [
  { value: 'roi_desc', label: 'ROI ↓' },
  { value: 'roi_asc', label: 'ROI ↑' },
  { value: 'process_desc', label: 'Process ↓' },
  { value: 'invest_desc', label: 'Investment ↓' },
]

export default function ExplorerSection() {
  const [tier, setTier] = useState('All')
  const [page, setPage] = useState(1)
  const PAGE_SIZE = 15

  const { data, loading, error, reload } = useFetch(
    () => companiesApi.list({ page, page_size: PAGE_SIZE, ...(tier !== 'All' ? { tier } : {}) }),
    [tier, page]
  )

  const changeTier = (t) => { setTier(t); setPage(1) }

  const totalPages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1

  return (
    <section id="explorer" className={styles.section}>
      <div className={`${styles.inner} container`}>

        <Reveal>
          <span className="eyebrow" style={{ color: 'var(--amber)' }}>
            The dataset
          </span>
        </Reveal>

        <Reveal delay={0.1}>
          <h2 className={styles.heading}>
            Explore every<br />
            <span className="gradient-text">company</span>
          </h2>
        </Reveal>

        <Reveal delay={0.15}>
          <p className={styles.sub}>
            All 500 companies with their full capability profile. Filter by tier, hover any row for details.
          </p>
        </Reveal>

        <Reveal delay={0.2}>
          <div className={styles.controls}>
            <div className={styles.tierPicker}>
              {TIERS.map(t => (
                <button
                  key={t}
                  onClick={() => changeTier(t)}
                  className={tier === t ? styles.tierBtnActive : styles.tierBtn}
                  style={tier === t && t !== 'All' ? {
                    background: TIER_STYLE[t]?.bg,
                    borderColor: TIER_STYLE[t]?.color,
                    color: TIER_STYLE[t]?.color,
                  } : {}}
                >
                  {t === 'All' ? 'All tiers' : t}
                </button>
              ))}
            </div>
            {data && (
              <span className={styles.count}>
                {data.total} companies
              </span>
            )}
          </div>
        </Reveal>

        <Reveal delay={0.25}>
          <div className={styles.tableCard}>
            {loading && <Loading label="Fetching companies…" />}
            {error && <ErrorState message={error} onRetry={reload} />}

            {data && (
              <>
                <div className={styles.tableWrap}>
                  <table className={styles.table}>
                    <thead>
                      <tr>
                        <th>ID</th>
                        <th>Industry</th>
                        <th>Size</th>
                        <th>Invest</th>
                        <th>Process</th>
                        <th>Exec</th>
                        <th>Data</th>
                        <th>Change</th>
                        <th>ROI</th>
                        <th>Tier</th>
                      </tr>
                    </thead>
                    <tbody>
                      <AnimatePresence mode="wait">
                        {data.items.map((c, i) => {
                          const ts = TIER_STYLE[c.capability_tier] || {}
                          return (
                            <motion.tr
                              key={c.id}
                              initial={{ opacity: 0, y: 6 }}
                              animate={{ opacity: 1, y: 0 }}
                              transition={{ duration: 0.3, delay: i * 0.025 }}
                              className={styles.row}
                            >
                              <td className={styles.idCell}>{c.company_id}</td>
                              <td>{c.industry}</td>
                              <td className={styles.dimCell}>{c.company_size.split(' ')[0]}</td>
                              <td className={styles.monoCell}>${c.ai_investment_m.toFixed(1)}M</td>
                              <td>
                                <div className={styles.scoreBar}>
                                  <div className={styles.scoreBarFill} style={{ width: `${c.process_redesign_score * 10}%`, background: 'var(--violet)' }} />
                                  <span>{c.process_redesign_score.toFixed(1)}</span>
                                </div>
                              </td>
                              <td>
                                <div className={styles.scoreBar}>
                                  <div className={styles.scoreBarFill} style={{ width: `${c.exec_alignment_score * 10}%`, background: 'var(--blue)' }} />
                                  <span>{c.exec_alignment_score.toFixed(1)}</span>
                                </div>
                              </td>
                              <td className={styles.monoCell}>{c.data_quality_score.toFixed(1)}</td>
                              <td className={styles.monoCell}>{c.change_mgmt_score.toFixed(1)}</td>
                              <td className={styles.roiCell} style={{ color: c.roi_pct >= 0 ? 'var(--mint)' : 'var(--coral)' }}>
                                {c.roi_pct >= 0 ? '+' : ''}{c.roi_pct.toFixed(1)}%
                              </td>
                              <td>
                                <span className={styles.tierPill} style={{ background: ts.bg, color: ts.color }}>
                                  {c.capability_tier}
                                </span>
                              </td>
                            </motion.tr>
                          )
                        })}
                      </AnimatePresence>
                    </tbody>
                  </table>
                </div>

                <div className={styles.pagination}>
                  <span className={styles.pageInfo}>
                    Page {page} of {totalPages} · {data.total} total
                  </span>
                  <div className={styles.pageBtns}>
                    <button
                      disabled={page <= 1}
                      onClick={() => setPage(p => p - 1)}
                      className={styles.pageBtn}
                    >
                      ← Prev
                    </button>
                    <div className={styles.pageNumbers}>
                      {Array.from({ length: Math.min(totalPages, 5) }, (_, i) => {
                        const p = Math.max(1, Math.min(page - 2, totalPages - 4)) + i
                        if (p > totalPages) return null
                        return (
                          <button
                            key={p}
                            onClick={() => setPage(p)}
                            className={p === page ? styles.pageNumActive : styles.pageNum}
                          >
                            {p}
                          </button>
                        )
                      })}
                    </div>
                    <button
                      disabled={page >= totalPages}
                      onClick={() => setPage(p => p + 1)}
                      className={styles.pageBtn}
                    >
                      Next →
                    </button>
                  </div>
                </div>
              </>
            )}
          </div>
        </Reveal>
      </div>
    </section>
  )
}
