import { useEffect, useRef, useState } from 'react'
import { useInView } from 'framer-motion'

export default function AnimatedNumber({ value, prefix = '', suffix = '', duration = 1400 }) {
  const [display, setDisplay] = useState(0)
  const ref = useRef(null)
  const isInView = useInView(ref, { once: true, margin: '-10%' })
  const started = useRef(false)

  useEffect(() => {
    if (!isInView || started.current) return
    started.current = true
    const startTime = performance.now()
    const target = parseFloat(value)
    const isNeg = target < 0
    const abs = Math.abs(target)

    const tick = (now) => {
      const elapsed = now - startTime
      const progress = Math.min(elapsed / duration, 1)
      const eased = 1 - Math.pow(1 - progress, 3)
      const current = isNeg ? -(abs * eased) : abs * eased
      setDisplay(current)
      if (progress < 1) requestAnimationFrame(tick)
    }
    requestAnimationFrame(tick)
  }, [isInView, value, duration])

  const formatted =
    Math.abs(display) < 10
      ? display.toFixed(1)
      : Math.round(display).toString()

  return (
    <span ref={ref}>
      {prefix}{display < 0 ? '−' : ''}{Math.abs(parseFloat(formatted)).toFixed(
        Math.abs(display) < 10 && !Number.isInteger(parseFloat(value)) ? 1 : 0
      )}{suffix}
    </span>
  )
}
