import { useState } from 'react'
import { analyticsApi } from '../api/client'
import { useFetch } from '../hooks/useFetch'
import PageHeader from '../components/PageHeader.jsx'
import Panel from '../components/Panel.jsx'
import FeatureBars from '../components/FeatureBars.jsx'
import { Loading, ErrorState } from '../components/States.jsx'
import ROIScatter from '../components/ROIScatter.jsx'
import styles from './Drivers.module.css'

export default function Drivers() {
  const { data, loading, error, reload } = useFetch(() => analyticsApi.overview(), [])
  const [xAxis, setXAxis] = useState('process_redesign_score')

  const { data: scatter, loading: scatterLoading } = useFetch(
    () => analyticsApi.scatter(xAxis),
    [xAxis]
  )

  return (
    <div>
      <PageHeader
        eyebrow="The mechanism"
        title="What actually moves the ROI needle"
        sub="A Gradient Boosting model decomposes ROI variance across ten capability and investment signals. Two dimensions dominate everything else combined."
      />

      {loading && <Loading label="Ranking feature importance…" />}
      {error && <ErrorState message={error} onRetry={reload} />}

      {data && (
        <>
          <Panel
            title="Feature importance"
            sub="Share of ROI variance explained by each factor (Gradient Boosting, R²=0.91)"
          >
            <FeatureBars features={data.feature_importance} />
            <p className={styles.note}>
              Investment amount and pilot count — the two levers executives reach for first — together explain
              under 1% of ROI variance. Process redesign and executive alignment explain 58%.
            </p>
          </Panel>

          <Panel title="Explore the relationship" sub="Pick a factor to plot against realized ROI" className={styles.scatterPanel}>
            <div className={styles.axisPicker}>
              {[
                ['process_redesign_score', 'Process redesign'],
                ['exec_alignment_score', 'Executive alignment'],
                ['ai_investment_m', 'Investment ($M)'],
                ['data_quality_score', 'Data quality'],
                ['change_mgmt_score', 'Change management'],
              ].map(([key, label]) => (
                <button
                  key={key}
                  className={xAxis === key ? styles.axisBtnActive : styles.axisBtn}
                  onClick={() => setXAxis(key)}
                >
                  {label}
                </button>
              ))}
            </div>
            {scatterLoading ? (
              <Loading label="Plotting companies…" />
            ) : (
              scatter && <ROIScatter points={scatter.points} xLabel={xAxis} />
            )}
          </Panel>
        </>
      )}
    </div>
  )
}
