// A simple eight-pointed star (two overlapping squares), a common
// geometric motif, with a small balance-beam line through the centre.
export default function Logo({ size = 40 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" aria-hidden="true">
      <rect x="9" y="9" width="30" height="30" fill="none" stroke="#d6a33e" strokeWidth="2.5" />
      <rect x="9" y="9" width="30" height="30" fill="none" stroke="#d6a33e" strokeWidth="2.5" transform="rotate(45 24 24)" />
      <line x1="12" y1="24" x2="36" y2="24" stroke="#fcfaf4" strokeWidth="2" strokeLinecap="round" />
      <circle cx="24" cy="24" r="2.5" fill="#fcfaf4" />
    </svg>
  )
}