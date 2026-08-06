import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  RadarChart, Radar, PolarGrid, PolarAngleAxis, Cell, Legend,
} from 'recharts'
import { mlApi } from '../api/client.js'
import { useFetch } from '../hooks/useFetch.js'
import { Loading, ErrorState } from '../components/States.jsx'
import Reveal from '../components/Reveal.jsx'
import styles from './ModelLabSection.module.css'

const MODEL_COLORS = {
  LinearRegression:    '#8A8578',
  Ridge:               '#4D9FFF',
  RandomForest:        '#FFB627',
  GradientBoosting:    '#7C5CFF',
  XGBoost:             '#00E0A4',
  LightGBM:            '#FF4D6D',
}

const TABS = ['Leaderboard', 'Feature Importance', 'SHAP Explanations', 'Feature Engineering']

export default function ModelLabSection() {
  const [tab, setTab] = useState('Leaderboard')

  const { data: lb,   loading: lbLoad,   error: lbErr,   reload: lbReload   } = useFetch(() => mlApi.leaderboard(), [])
  const { data: fi,   loading: fiLoad,   error: fiErr                         } = useFetch(() => mlApi.featureImportance(), [])
  const { data: shap, loading: shapLoad, error: shapErr                       } = useFetch(() => mlApi.shapGlobal(), [])
  const { data: doc,  loading: docLoad                                         } = useFetch(() => mlApi.featuresDoc(), [])

  return (
    <section id="lab" className={styles.section}>
      <div className={styles.blob} />
      <div className={`${styles.inner} container`}>

        <Reveal>
          <span className="eyebrow" style={{ color: 'var(--violet-bright)' }}>
            Model Laboratory
          </span>
        </Reveal>

        <Reveal delay={0.1}>
          <h2 className={styles.heading}>
            6 models competed.<br />
            <span className="gradient-text">One champion emerged.</span>
          </h2>
        </Reveal>

        <Reveal delay={0.15}>
          <p className={styles.sub}>
            Every model trained on the same data with 5-fold cross-validation.
            Feature importances derived from the champion. SHAP values explain every prediction.
          </p>
        </Reveal>

        <Reveal delay={0.2}>
          <div className={styles.tabs}>
            {TABS.map(t => (
              <button key={t} onClick={() => setTab(t)}
                className={tab === t ? styles.tabActive : styles.tab}>
                {t}
              </button>
            ))}
          </div>
        </Reveal>

        {/* ── LEADERBOARD TAB ── */}
        {tab === 'Leaderboard' && (
          <Reveal delay={0.25}>
            {lbLoad && <Loading label="Running model competition…" />}
            {lbErr  && <ErrorState message={lbErr} onRetry={lbReload} />}
            {lb && (
              <div className={styles.card}>
                <div className={styles.cardHead}>
                  <span className={styles.cardTitle}>Model competition results</span>
                  <span className={styles.cardSub}>5-fold cross-validation · same train/test split</span>
                </div>

                {/* Champion callout */}
                {lb.champion && (
                  <div className={styles.championBadge}>
                    <span className={styles.champIcon}>🏆</span>
                    <div>
                      <div className={styles.champName}>{lb.champion.model_name}</div>
                      <div className={styles.champStats}>
                        CV R² {lb.champion.cv_r2_mean?.toFixed(3)} ±{lb.champion.cv_r2_std?.toFixed(3)}
                        &nbsp;·&nbsp;Test R² {lb.champion.r2_test?.toFixed(3)}
                        &nbsp;·&nbsp;MAE {lb.champion.mae_test?.toFixed(1)}%
                      </div>
                    </div>
                  </div>
                )}

                {/* Leaderboard table */}
                <div className={styles.tableWrap}>
                  <table className={styles.table}>
                    <thead>
                      <tr>
                        <th>Rank</th><th>Model</th><th>CV R²</th>
                        <th>Test R²</th><th>MAE</th><th>RMSE</th>
                        <th>Train time</th><th>Overfit gap</th>
                      </tr>
                    </thead>
                    <tbody>
                      {lb.models?.map((m, i) => (
                        <tr key={m.model_name} className={m.is_champion ? styles.champRow : ''}>
                          <td className={styles.rankCell}>
                            {m.is_champion ? '🏆' : `#${m.rank}`}
                          </td>
                          <td>
                            <div className={styles.modelName}>
                              <span className={styles.modelDot}
                                style={{ background: MODEL_COLORS[m.model_name] || '#666' }} />
                              {m.model_name}
                            </div>
                          </td>
                          <td className={styles.metricCell}>
                            <span style={{ color: 'var(--mint)', fontWeight: 600 }}>
                              {m.cv_r2_mean?.toFixed(3)}
                            </span>
                            <span className={styles.metricSub}>±{m.cv_r2_std?.toFixed(3)}</span>
                          </td>
                          <td className={styles.mono}>{m.r2_test?.toFixed(3)}</td>
                          <td className={styles.mono}>{m.mae_test?.toFixed(1)}%</td>
                          <td className={styles.mono}>{m.rmse_test?.toFixed(1)}</td>
                          <td className={styles.mono}>{m.training_time_s?.toFixed(2)}s</td>
                          <td className={styles.mono}
                            style={{ color: Math.abs(m.overfitting_gap || 0) > 0.05 ? 'var(--amber)' : 'var(--mint)' }}>
                            {m.overfitting_gap?.toFixed(3)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {/* CV R² bar chart */}
                <div className={styles.chartTitle}>Cross-validation R² by model</div>
                <ResponsiveContainer width="100%" height={200}>
                  <BarChart data={lb.models} margin={{ left: 8, right: 24, top: 8, bottom: 4 }}>
                    <XAxis dataKey="model_name" tick={{ fontSize: 11, fill: 'var(--text-lo)', fontFamily: 'Inter' }}
                      axisLine={false} tickLine={false} />
                    <YAxis domain={[0, 1]} tick={{ fontSize: 11, fill: 'var(--text-lo)', fontFamily: 'JetBrains Mono' }}
                      axisLine={false} tickLine={false} tickFormatter={v => v.toFixed(1)} />
                    <Tooltip formatter={(v) => [v?.toFixed(3), 'CV R²']}
                      contentStyle={{ background: 'var(--void-card)', border: '1px solid var(--border-dark)', borderRadius: 8, fontFamily: 'Inter', fontSize: 12 }} />
                    <Bar dataKey="cv_r2_mean" radius={[4, 4, 0, 0]} barSize={36}>
                      {lb.models?.map((m) => (
                        <Cell key={m.model_name}
                          fill={m.is_champion ? 'var(--mint)' : MODEL_COLORS[m.model_name] || '#666'}
                          fillOpacity={m.is_champion ? 1 : 0.65} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </Reveal>
        )}

        {/* ── FEATURE IMPORTANCE TAB ── */}
        {tab === 'Feature Importance' && (
          <Reveal delay={0.25}>
            {fiLoad && <Loading label="Loading feature importances…" />}
            {fiErr  && <ErrorState message={fiErr} />}
            {fi && (
              <div className={styles.card}>
                <div className={styles.cardHead}>
                  <span className={styles.cardTitle}>Feature importance — {fi.model_name}</span>
                  <span className={styles.cardSub}>Share of ROI variance explained by each of the 27 features</span>
                </div>
                <div className={styles.fiList}>
                  {fi.feature_importance?.slice(0, 15).map((f, i) => {
                    const isEngineered = !['process_redesign_score','exec_alignment_score',
                      'change_mgmt_score','data_quality_score','talent_score',
                      'governance_score','culture_score','integration_depth_score',
                      'ai_investment_m','pilot_count'].includes(f.feature)
                    return (
                      <div key={f.feature} className={styles.fiRow}>
                        <div className={styles.fiLabel}>
                          {f.label}
                          {isEngineered && <span className={styles.engBadge}>engineered</span>}
                        </div>
                        <div className={styles.fiTrack}>
                          <motion.div className={styles.fiFill}
                            style={{ background: isEngineered ? 'var(--mint)' : 'var(--violet)' }}
                            initial={{ width: 0 }}
                            animate={{ width: `${Math.min((f.importance_pct / 30) * 100, 100)}%` }}
                            transition={{ duration: 0.7, delay: i * 0.04, ease: [0.16,1,0.3,1] }} />
                        </div>
                        <div className={styles.fiPct}>{f.importance_pct?.toFixed(1)}%</div>
                      </div>
                    )
                  })}
                </div>
                <div className={styles.fiNote}>
                  <span style={{ color: 'var(--violet-bright)' }}>■</span> Raw feature &nbsp;
                  <span style={{ color: 'var(--mint)' }}>■</span> Engineered feature
                </div>
              </div>
            )}
          </Reveal>
        )}

        {/* ── SHAP TAB ── */}
        {tab === 'SHAP Explanations' && (
          <Reveal delay={0.25}>
            {shapLoad && <Loading label="Loading SHAP values…" />}
            {shapErr  && <ErrorState message="SHAP values not available. Ensure shap is installed and rerun seed." />}
            {shap && (
              <div className={styles.twoCol}>
                <div className={styles.card}>
                  <div className={styles.cardHead}>
                    <span className={styles.cardTitle}>Mean |SHAP| — global importance</span>
                    <span className={styles.cardSub}>Average absolute impact on ROI prediction</span>
                  </div>
                  {shap.global_importance?.slice(0, 12).map((f, i) => (
                    <div key={f.feature} className={styles.shapRow}>
                      <div className={styles.shapLabel}>{f.feature.replace(/_/g, ' ')}</div>
                      <div className={styles.shapBarWrap}>
                        <motion.div className={styles.shapBarPos}
                          style={{ width: `${Math.min(f.importance_pct / 30 * 100, 100)}%` }}
                          initial={{ width: 0 }}
                          animate={{ width: `${Math.min(f.importance_pct / 30 * 100, 100)}%` }}
                          transition={{ duration: 0.6, delay: i * 0.04 }} />
                      </div>
                      <div className={styles.shapVal}>{f.mean_abs_shap?.toFixed(3)}</div>
                    </div>
                  ))}
                  <div className={styles.shapNote}>
                    Base value: {shap.base_value?.toFixed(1)}% &nbsp;·&nbsp;
                    Computed on {shap.n_samples} samples
                  </div>
                </div>
                <div className={styles.card}>
                  <div className={styles.cardHead}>
                    <span className={styles.cardTitle}>How to read SHAP</span>
                  </div>
                  <div className={styles.shapExplainer}>
                    <div className={styles.shapExItem}>
                      <div className={styles.shapExNum} style={{ color: 'var(--mint)' }}>+</div>
                      <div>
                        <div className={styles.shapExTitle}>Positive SHAP value</div>
                        <div className={styles.shapExText}>
                          This feature pushed the predicted ROI <strong>above</strong> the dataset average
                          for this specific company. E.g. +18 means this factor added 18% to the prediction.
                        </div>
                      </div>
                    </div>
                    <div className={styles.shapExItem}>
                      <div className={styles.shapExNum} style={{ color: 'var(--coral)' }}>−</div>
                      <div>
                        <div className={styles.shapExTitle}>Negative SHAP value</div>
                        <div className={styles.shapExText}>
                          This feature <strong>suppressed</strong> the ROI prediction below average.
                          E.g. −23 means weak process redesign cost this company 23% ROI.
                        </div>
                      </div>
                    </div>
                    <div className={styles.shapExItem}>
                      <div className={styles.shapExNum} style={{ color: 'var(--violet-bright)' }}>Σ</div>
                      <div>
                        <div className={styles.shapExTitle}>Sum property</div>
                        <div className={styles.shapExText}>
                          All SHAP values sum exactly to the gap between the base value
                          (dataset mean) and the individual prediction. This is mathematically guaranteed.
                        </div>
                      </div>
                    </div>
                    <div className={styles.shapCallout}>
                      Unlike feature importance (which is global), SHAP explains
                      <strong> each individual prediction</strong> — the same model
                      gives different explanations for different companies.
                    </div>
                  </div>
                </div>
              </div>
            )}
          </Reveal>
        )}

        {/* ── FEATURE ENGINEERING TAB ── */}
        {tab === 'Feature Engineering' && (
          <Reveal delay={0.25}>
            {docLoad && <Loading label="Loading feature docs…" />}
            {doc && (
              <div className={styles.twoCol}>
                <div className={styles.card}>
                  <div className={styles.cardHead}>
                    <span className={styles.cardTitle}>Feature engineering pipeline</span>
                    <span className={styles.cardSub}>{doc.total_features} total features · {doc.raw_features} raw + {doc.engineered_features} engineered</span>
                  </div>
                  {Object.entries(doc.feature_groups || {}).map(([group, feats]) => (
                    <div key={group} className={styles.featGroup}>
                      <div className={styles.featGroupName}>{group.replace(/_/g, ' ')}</div>
                      <div className={styles.featTags}>
                        {feats.map(f => (
                          <span key={f} className={styles.featTag}>{f}</span>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
                <div className={styles.card}>
                  <div className={styles.cardHead}>
                    <span className={styles.cardTitle}>Causal weights</span>
                    <span className={styles.cardSub}>Domain knowledge encoded in org_readiness_score</span>
                  </div>
                  {Object.entries(doc.causal_weights || {}).map(([k, w]) => (
                    <div key={k} className={styles.cwRow}>
                      <div className={styles.cwLabel}>{k.replace(/_score$/, '').replace(/_/g, ' ')}</div>
                      <div className={styles.cwTrack}>
                        <div className={styles.cwFill} style={{ width: `${w * 400}%` }} />
                      </div>
                      <div className={styles.cwVal}>{(w * 100).toFixed(0)}%</div>
                    </div>
                  ))}
                  <div className={styles.shapCallout} style={{ marginTop: 16 }}>
                    {doc.description}
                  </div>
                </div>
              </div>
            )}
          </Reveal>
        )}
      </div>
    </section>
  )
}
