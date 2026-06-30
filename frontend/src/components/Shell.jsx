import { NavLink } from 'react-router-dom'
import styles from './Shell.module.css'

const NAV = [
  { to: '/', label: 'Overview', num: '01' },
  { to: '/drivers', label: 'ROI Drivers', num: '02' },
  { to: '/simulator', label: 'Simulator', num: '03' },
  { to: '/explorer', label: 'Company Explorer', num: '04' },
]

export default function Shell({ children }) {
  return (
    <div className={styles.wrap}>
      <aside className={styles.rail}>
        <div className={styles.brand}>
          <div className={styles.brandMark}>AI</div>
          <div>
            <div className={styles.brandTitle}>Adoption Paradox</div>
            <div className={styles.brandSub}>Capability &amp; ROI Atlas</div>
          </div>
        </div>

        <nav className={styles.nav}>
          {NAV.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) =>
                isActive ? `${styles.navItem} ${styles.navItemActive}` : styles.navItem
              }
            >
              <span className={styles.navNum}>{item.num}</span>
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className={styles.railFooter}>
          <div className={styles.statLine}>
            <span>Model</span>
            <span className={styles.mono}>GBR · R² 0.91</span>
          </div>
          <div className={styles.statLine}>
            <span>Sample</span>
            <span className={styles.mono}>500 companies</span>
          </div>
        </div>
      </aside>

      <main className={styles.main}>{children}</main>
    </div>
  )
}
