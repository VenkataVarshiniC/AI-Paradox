import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'

export default function IndustryChart({ data }) {
  const sorted = [...data].sort((a, b) => b.avg_roi - a.avg_roi)

  return (
    <ResponsiveContainer width="100%" height={240}>
      <BarChart data={sorted} layout="vertical" margin={{ left: 8, right: 24, top: 4, bottom: 4 }}>
        <XAxis type="number" tick={{ fontSize: 11, fontFamily: 'JetBrains Mono' }} tickFormatter={(v) => `${v}%`} axisLine={false} tickLine={false} />
        <YAxis
          dataKey="industry"
          type="category"
          width={150}
          tick={{ fontSize: 11.5, fontFamily: 'Inter' }}
          axisLine={false}
          tickLine={false}
        />
        <Tooltip
          formatter={(v) => [`${v.toFixed(1)}%`, 'Avg ROI']}
          contentStyle={{
            fontFamily: 'Inter',
            fontSize: 12,
            borderRadius: 8,
            border: '1px solid rgba(11,14,20,0.12)',
          }}
        />
        <Bar dataKey="avg_roi" radius={[0, 3, 3, 0]} barSize={14}>
          {sorted.map((entry, i) => (
            <Cell
              key={i}
              fill={entry.avg_roi > 25 ? '#1D9E75' : entry.avg_roi > 15 ? '#6B5FFF' : '#BA7517'}
            />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
