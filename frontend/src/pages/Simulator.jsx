import { useState, useCallback, useRef } from 'react'
import { simulatorApi } from '../api/client'
import PageHeader from '../components/PageHeader.jsx'
import Panel from '../components/Panel.jsx'
import { Loading, ErrorState } from '../components/States.jsx'
import styles from './Simulator.module.css'

const SLIDERS = [
  { key: 'process_redesign_score', label: 'Process redesign quality', max: 10, step: 0.1 },
  { key: 'exec_alignment_score', label: 'Executive alignment', max: 10, step: 0.1 },
  { key: 'change_mgmt_score', label: 'Change management', max: 10, step: 0.1 },
  { key: 'data_quality_score', label: 'Data quality', max: 10, step: 0.1 },
  { key: 'talent_score', label: 'Talent & AI skills', max: 10, step: 0.1 },
  { key: 'governance_score', label: 'AI governance', max: 10, step: 0.1 },
  { key: 'culture_score', label: 'Culture readiness', max: 10, step: 0.1 },
  { key: 'integration_depth_score', label: 'Integration depth', max: 10, step: 0.1 },
  { key: 'ai_investment_m', label: 'AI investment ($M)', max: 50, step: 0.5 },
  { key: 'pilot_count', label: 'Number of AI pilots', max: 20, step: 1, isInt: true },
]

const DEFAULTS = {
  process_redesign_score: 5,
  exec_alignment_score: 5,
  change_mgmt_score: 5,
  data_quality_score: 5,
  talent_score: 5,
  governance_score: 5,
  culture_score: 5,
  integration_depth_score: 5,
  ai_investment_m: 5,
  pilot_count: 5,
}

const TIER_COLOR = {
  Lagging: '#D14343',
  Experimenting: '#BA7517',
  Scaling: '#185FA5',
  'High Performer': '#1D9E75',
}

export default function Simulator() {
  const [values, setValues] = useState(DEFAULTS)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const debounceRef = useRef(null)

  const runPrediction = useCallback((vals) => {
    setLoading(true)
    setError(null)
    simulatorApi
      .predict(vals)
      .then((res) => setResult(res))
      .catch((err) => setError(err?.response?.data?.detail || 'Prediction failed'))
      .finally(() => setLoading(false))
  }, [])

  const updateValue = (key, raw, isInt) => {
    const val = isInt ? parseInt(raw, 10) : parseFloat(raw)
    const next = { ...values, [key]: val }
    setValues(next)
    clearTimeout(debounceRef.current)
    debounceRef.current = setTimeout(() => runPrediction(next), 220)
  }

  // run once on mount
  useState(() => {
    runPrediction(DEFAULTS)
  })

  return (
    <div>
      <PageHeader
        eyebrow="The instrument"
        title="Model your own AI ROI"
        sub="Move the sliders to match your organization's current state. The model predicts realized ROI and your capability tier using the same Gradient Boosting model trained on the 500-company dataset."
      />

      <div className={styles.layout}>
        <Panel title="Capability inputs" sub="0–10 scale, except investment and pilots">
          <div className={styles.sliders}>
            {SLIDERS.map((s) => (
              <div className={styles.sliderRow} key={s.key}>
                <div className={styles.sliderLabel}>
                  <span>{s.label}</span>
                  <span className={styles.sliderVal}>
                    {s.isInt ? values[s.key] : values[s.key].toFixed(1)}
                  </span>
                </div>
                <input
                  type="range"
                  min={s.key === 'pilot_count' ? 1 : 0}
                  max={s.max}
                  step={s.step}
                  value={values[s.key]}
                  onChange={(e) => updateValue(s.key, e.target.value, s.isInt)}
                  className={styles.slider}
                />
              </div>
            ))}
          </div>
        </Panel>

        <div className={styles.resultCol}>
          <Panel title="Predicted outcome">
            {loading && !result && <Loading label="Running model…" />}
            {error && <ErrorState message={error} />}
            {result && (
              <>
                <div className={styles.roiOutput}>
                  <div
                    className={styles.roiBig}
                    style={{ color: result.predicted_roi >= 0 ? 'var(--signal-pos)' : 'var(--signal-neg)' }}
                  >
                    {result.predicted_roi >= 0 ? '+' : ''}
                    {result.predicted_roi}%
                  </div>
                  <div className={styles.tierBadge}>
                    <span
                      className={styles.tierDot}
                      style={{ background: TIER_COLOR[result.predicted_tier] }}
                    />
                    {result.predicted_tier}
                  </div>
                </div>

                <p className={styles.recommendation}>{result.recommendation}</p>

                {result.gap_analysis?.length > 0 && (
                  <div className={styles.gapSection}>
                    <div className="eyebrow" style={{ marginBottom: 10 }}>
                      Top improvement levers
                    </div>
                    {result.gap_analysis.slice(0, 3).map((g) => (
                      <div className={styles.gapRow} key={g.feature}>
                        <span className={styles.gapLabel}>{g.label}</span>
                        <span className={styles.gapScore}>{g.current_score}/10</span>
                        <span className={styles.gapUplift}>+{g.roi_uplift_if_maxed}% potential</span>
                      </div>
                    ))}
                  </div>
                )}
              </>
            )}
          </Panel>

          {result?.benchmark && (
            <Panel title="vs. High performers" sub="Average scores for the top 6% tier">
              <div className={styles.benchRows}>
                {[
                  ['Process redesign', values.process_redesign_score, result.benchmark.avg_process_redesign],
                  ['Exec alignment', values.exec_alignment_score, result.benchmark.avg_exec_alignment],
                  ['Change mgmt', values.change_mgmt_score, result.benchmark.avg_change_mgmt],
                  ['Data quality', values.data_quality_score, result.benchmark.avg_data_quality],
                ].map(([label, you, bench]) => (
                  <div className={styles.benchRow} key={label}>
                    <span className={styles.benchLabel}>{label}</span>
                    <div className={styles.benchBars}>
                      <div className={styles.benchTrack}>
                        <div className={styles.benchFillYou} style={{ width: `${(you / 10) * 100}%` }} />
                      </div>
                      <div className={styles.benchTrack}>
                        <div className={styles.benchFillBench} style={{ width: `${(bench / 10) * 100}%` }} />
                      </div>
                    </div>
                    <span className={styles.benchNums}>
                      {you.toFixed(1)} <span className={styles.vs}>vs</span> {bench.toFixed(1)}
                    </span>
                  </div>
                ))}
              </div>
            </Panel>
          )}
        </div>
      </div>
    </div>
  )
}
