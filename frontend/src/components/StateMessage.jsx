import { CircleAlert, Inbox } from 'lucide-react'

/** One consistent block for loading, empty and error moments. */
export default function StateMessage({ kind = 'empty', title, children, action }) {
  if (kind === 'loading') {
    return (
      <div className="state" role="status">
        <div className="spinner" />
        <p>{title || 'Loading'}</p>
      </div>
    )
  }

  const Icon = kind === 'error' ? CircleAlert : Inbox

  return (
    <div className="state" role={kind === 'error' ? 'alert' : undefined}>
      <Icon size={32} aria-hidden="true" />
      {title && <h2>{title}</h2>}
      {children && <p>{children}</p>}
      {action}
    </div>
  )
}
