import { useState } from 'react'
import { companiesApi } from '../api/client'
import { useFetch } from '../hooks/useFetch'
import PageHeader from '../components/PageHeader.jsx'
import Panel from '../components/Panel.jsx'
import { Loading, ErrorState } from '../components/States.jsx'
import styles from './Explorer.module.css'

const TIERS = ['All', 'Lagging', 'Experimenting', 'Scaling', 'High Performer']
const TIER_CLASS = {
  Lagging: styles.pillLag,
  Experimenting: styles.pillExp,
  Scaling: styles.pillSca,
  'High Performer': styles.pillHp,
}

export default function Explorer() {
  const [tier, setTier] = useState('All')
  const [page, setPage] = useState(1)
  const pageSize = 20

  const { data, loading, error, reload } = useFetch(
    () =>
      companiesApi.list({
        page,
        page_size: pageSize,
        ...(tier !== 'All' ? { tier } : {}),
      }),
    [tier, page]
  )

  const handleTierChange = (t) => {
    setTier(t)
    setPage(1)
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.total / pageSize)) : 1

  return (
    <div>
      <PageHeader
        eyebrow="The dataset"
        title="Company explorer"
        sub="Browse all 500 companies in the portfolio with their capability scores, realized ROI, and assigned tier."
      />

      <Panel>
        <div className={styles.filterRow}>
          {TIERS.map((t) => (
            <button
              key={t}
              className={tier === t ? styles.filterBtnActive : styles.filterBtn}
              onClick={() => handleTierChange(t)}
            >
              {t === 'All' ? 'All tiers' : t}
            </button>
          ))}
        </div>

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
                    <th>Exec align</th>
                    <th>Data qual.</th>
                    <th>Change mgmt</th>
                    <th>ROI</th>
                    <th>Tier</th>
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((c) => (
                    <tr key={c.id}>
                      <td className="mono">{c.company_id}</td>
                      <td>{c.industry}</td>
                      <td className={styles.sizeCell}>{c.company_size}</td>
                      <td className="mono">${c.ai_investment_m.toFixed(1)}M</td>
                      <td className="mono">{c.process_redesign_score.toFixed(1)}</td>
                      <td className="mono">{c.exec_alignment_score.toFixed(1)}</td>
                      <td className="mono">{c.data_quality_score.toFixed(1)}</td>
                      <td className="mono">{c.change_mgmt_score.toFixed(1)}</td>
                      <td
                        className="mono"
                        style={{
                          fontWeight: 600,
                          color: c.roi_pct >= 0 ? 'var(--signal-pos)' : 'var(--signal-neg)',
                        }}
                      >
                        {c.roi_pct >= 0 ? '+' : ''}
                        {c.roi_pct.toFixed(1)}%
                      </td>
                      <td>
                        <span className={`${styles.pill} ${TIER_CLASS[c.capability_tier]}`}>
                          {c.capability_tier}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className={styles.pagination}>
              <span className={styles.pageInfo}>
                {data.total} companies · page {page} of {totalPages}
              </span>
              <div className={styles.pageBtns}>
                <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)} className={styles.pageBtn}>
                  Previous
                </button>
                <button
                  disabled={page >= totalPages}
                  onClick={() => setPage((p) => p + 1)}
                  className={styles.pageBtn}
                >
                  Next
                </button>
              </div>
            </div>
          </>
        )}
      </Panel>
    </div>
  )
}
