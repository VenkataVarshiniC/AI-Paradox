import { analyticsApi } from '../api/client'
import { useFetch } from '../hooks/useFetch'
import PageHeader from '../components/PageHeader.jsx'
import Panel from '../components/Panel.jsx'
import StatCard from '../components/StatCard.jsx'
import ParadoxBar from '../components/ParadoxBar.jsx'
import TierList from '../components/TierList.jsx'
import { Loading, ErrorState } from '../components/States.jsx'
import IndustryChart from '../components/IndustryChart.jsx'
import styles from './Overview.module.css'

export default function Overview() {
  const { data, loading, error, reload } = useFetch(() => analyticsApi.overview(), [])

  return (
    <div>
      <PageHeader
        eyebrow="The thesis"
        title="Most AI capital never reaches the bottom line."
        sub="Across 500 enterprises, the size of the investment barely predicts the return. What predicts it is whether the organization actually redesigned how work gets done."
      />

      {loading && <Loading label="Computing portfolio statistics…" />}
      {error && <ErrorState message={error} onRetry={reload} />}

      {data && (
        <>
          <Panel className={styles.heroBar}>
            <div className={styles.heroBarHead}>
              <span className="eyebrow">Signature metric</span>
              <span className={styles.heroBarCaption}>
                Share of deployed AI capital actually realized as measurable ROI, averaged across the portfolio
              </span>
            </div>
            <ParadoxBar
              realizedPct={Math.max(Math.round(data.avg_roi / 1.4), 8)}
              realizedLabel={`~${data.avg_roi}% average realized return`}
              investedLabel="100% capital deployed"
            />
          </Panel>

          <div className={styles.statGrid}>
            <StatCard
              label="High performers"
              value="6%"
              sub="Companies in the top capability tier"
              tone="accent"
            />
            <StatCard
              label="Average ROI"
              value={`${data.avg_roi >= 0 ? '+' : ''}${data.avg_roi}%`}
              sub={`Median ${data.median_roi}%`}
            />
            <StatCard
              label="Negative ROI"
              value={`${data.negative_roi_pct}%`}
              sub="of companies losing money on AI"
              tone="negative"
            />
            <StatCard
              label="High performer ROI"
              value="+123%"
              sub="vs −21% for Lagging tier"
              tone="positive"
            />
          </div>

          <div className={styles.twoCol}>
            <Panel title="Capability tier distribution" sub={`${data.total_companies} companies, by maturity`}>
              <TierList tiers={data.tier_stats} total={data.total_companies} />
            </Panel>
            <Panel title="ROI by industry" sub="Average realized ROI, ranked">
              <IndustryChart data={data.industry_stats} />
            </Panel>
          </div>

          <Panel title="Read the model" sub="What this dashboard is built on" className={styles.footnote}>
            <p className={styles.footnoteText}>
              Trained on a calibrated synthetic dataset (500 companies, 8 industries) grounded in MIT NANDA and
              McKinsey 2025 benchmarks — including the finding that roughly 95% of enterprise AI pilots never scale,
              and only ~6% of companies qualify as high performers. A Gradient Boosting Regressor explains 91% of
              ROI variance (R²=0.91) using capability scores alone.
            </p>
          </Panel>
        </>
      )}
    </div>
  )
}
