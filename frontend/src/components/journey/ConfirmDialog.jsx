import { useEffect, useRef } from 'react'

export default function ConfirmDialog({ title, message, confirmLabel, onConfirm, onCancel }) {
  const dialogRef = useRef(null)

  // The native dialog traps focus and closes on Escape for us.
  useEffect(() => {
    const dialog = dialogRef.current
    if (!dialog.open) dialog.showModal()
  }, [])

  return (
    <dialog
      ref={dialogRef}
      className="dialog card"
      aria-labelledby="dialog-title"
      onCancel={(event) => {
        event.preventDefault()
        onCancel()
      }}
    >
      <h2 id="dialog-title">{title}</h2>
      <p>{message}</p>
      <div className="dialog__actions">
        <button type="button" className="btn btn--secondary" onClick={onCancel}>Keep my roadmaps</button>
        <button type="button" className="btn btn--primary" onClick={onConfirm}>{confirmLabel}</button>
      </div>
    </dialog>
  )
}
