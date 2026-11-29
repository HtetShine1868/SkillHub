// Reusable MemberAvatar component
// Shows initials with a gradient background

const COLORS = [
  ['var(--warning-text)', 'var(--warning-text)'],
  ['var(--success-text)', 'var(--success-text)'],
  ['var(--brand-text)', 'var(--brand-text)'],
  ['var(--text-strong)', 'var(--highlight-text)'],
  ['var(--text-strong)', 'var(--brand-text)'],
  ['var(--text-strong)', 'var(--danger-text)'],
]

function getColor(name) {
  const idx = (name?.charCodeAt(0) || 0) % COLORS.length
  return COLORS[idx]
}

export default function MemberAvatar({ name, initials, size = 'default', style = {} }) {
  const [bg, accent] = getColor(name)
  const sizeClass =
    size === 'sm' ? 'member-avatar--sm'
    : size === 'lg' ? 'member-avatar--lg'
    : size === 'xl' ? 'member-avatar--xl'
    : ''

  return (
    <div
      className={`member-avatar ${sizeClass}`}
      style={{
        background: `linear-gradient(135deg, ${bg} 0%, ${accent} 100%)`,
        ...style,
      }}
      aria-label={name}
      title={name}
    >
      {initials || (name ? name.slice(0, 2).toUpperCase() : '??')}
    </div>
  )
}
