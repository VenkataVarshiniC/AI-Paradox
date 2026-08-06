import { useState, useEffect } from 'react'
import { motion, useScroll, useSpring } from 'framer-motion'
import styles from './Nav.module.css'

const LINKS = [
  { id: 'thesis',   label: 'Thesis'    },
  { id: 'drivers',  label: 'Drivers'   },
  { id: 'lab',      label: 'Model Lab' },
  { id: 'causal',   label: 'Causal'    },
  { id: 'simulator',label: 'Simulator' },
  { id: 'deepdive', label: 'Deep Dive' },
  { id: 'explorer', label: 'Explorer'  },
]

export default function Nav() {
  const [active, setActive] = useState('thesis')
  const [scrolled, setScrolled] = useState(false)
  const { scrollYProgress } = useScroll()
  const progress = useSpring(scrollYProgress, { stiffness: 100, damping: 30 })

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 40)
    window.addEventListener('scroll', onScroll)
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) setActive(entry.target.id)
        })
      },
      { rootMargin: '-40% 0px -55% 0px' }
    )
    LINKS.forEach(l => {
      const el = document.getElementById(l.id)
      if (el) observer.observe(el)
    })
    return () => observer.disconnect()
  }, [])

  const scrollTo = (id) => {
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' })
  }

  return (
    <>
      <motion.div className={styles.progress} style={{ scaleX: progress }} />
      <header className={`${styles.nav} ${scrolled ? styles.navScrolled : ''}`}>
        <div className={`${styles.inner} container`}>
          <button className={styles.brand} onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}>
            <span className={styles.brandMark}>AI</span>
            <span className={styles.brandText}>Adoption Paradox</span>
          </button>
          <nav className={styles.links}>
            {LINKS.map(l => (
              <button key={l.id} onClick={() => scrollTo(l.id)}
                className={active === l.id ? styles.linkActive : styles.link}>
                {l.label}
              </button>
            ))}
          </nav>
        </div>
      </header>
    </>
  )
}
