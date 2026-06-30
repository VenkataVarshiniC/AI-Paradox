import {
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from 'recharts'

const TIER_COLOR = {
  Lagging: '#D14343',
  Experimenting: '#BA7517',
  Scaling: '#185FA5',
  'High Performer': '#1D9E75',
}

const AXIS_LABELS = {
  process_redesign_score: 'Process redesign score',
  exec_alignment_score: 'Executive alignment score',
  ai_investment_m: 'Investment ($M)',
  data_quality_score: 'Data quality score',
  change_mgmt_score: 'Change management score',
}

export default function ROIScatter({ points, xLabel }) {
  const byTier = points.reduce((acc, p) => {
    acc[p.tier] = acc[p.tier] || []
    acc[p.tier].push(p)
    return acc
  }, {})

  return (
    <div>
      <ResponsiveContainer width="100%" height={300}>
        <ScatterChart margin={{ top: 8, right: 24, bottom: 8, left: 8 }}>
          <CartesianGrid stroke="rgba(11,14,20,0.06)" />
          <XAxis
            type="number"
            dataKey="x"
            name={AXIS_LABELS[xLabel] || xLabel}
            tick={{ fontSize: 11, fontFamily: 'JetBrains Mono' }}
            axisLine={false}
            tickLine={false}
            label={{
              value: AXIS_LABELS[xLabel] || xLabel,
              position: 'insideBottom',
              offset: -4,
              fontSize: 11,
              fill: '#8A8578',
            }}
          />
          <YAxis
            type="number"
            dataKey="y"
            name="ROI %"
            tick={{ fontSize: 11, fontFamily: 'JetBrains Mono' }}
            axisLine={false}
            tickLine={false}
            tickFormatter={(v) => `${v}%`}
            label={{ value: 'ROI %', angle: -90, position: 'insideLeft', fontSize: 11, fill: '#8A8578' }}
          />
          <Tooltip
            cursor={{ strokeDasharray: '3 3' }}
            content={({ payload }) => {
              if (!payload || !payload.length) return null
              const p = payload[0].payload
              return (
                <div
                  style={{
                    background: '#fff',
                    border: '1px solid rgba(11,14,20,0.12)',
                    borderRadius: 8,
                    padding: '8px 12px',
                    fontFamily: 'Inter',
                    fontSize: 12,
                  }}
                >
                  <strong>{p.company_id}</strong> · {p.industry}
                  <br />
                  {(AXIS_LABELS[xLabel] || xLabel)}: {p.x}
                  <br />
                  ROI: {p.roi_pct > 0 ? '+' : ''}
                  {p.roi_pct}%
                </div>
              )
            }}
          />
          {Object.entries(byTier).map(([tier, pts]) => (
            <Scatter key={tier} data={pts} fill={TIER_COLOR[tier]} fillOpacity={0.7} />
          ))}
        </ScatterChart>
      </ResponsiveContainer>
      <div style={{ display: 'flex', gap: 16, marginTop: 8, flexWrap: 'wrap' }}>
        {Object.keys(TIER_COLOR).map((tier) => (
          <div key={tier} style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 11.5, color: '#8A8578' }}>
            <span style={{ width: 8, height: 8, borderRadius: '50%', background: TIER_COLOR[tier], display: 'inline-block' }} />
            {tier}
          </div>
        ))}
      </div>
    </div>
  )
}
