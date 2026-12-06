import { ArrowRight, Compass, Target } from 'lucide-react'

export default function StartView({ hasRoadmap, onDiscover, onBrowse, onOpenRoadmap }) {
  return (
    <section className="journey__section start">
      <header className="journey__heading">
        <h1>Where do you want to go?</h1>
        <p>Your roadmap starts with a destination. Choose how to find yours.</p>
      </header>

      <div className="start__choices">
        <button type="button" className="start__choice start__choice--lead" onClick={onDiscover}>
          <Compass size={28} aria-hidden="true" />
          <strong>Help me find a career</strong>
          <span>Answer easy questions about what you enjoy and how you like to work. No tech knowledge needed. About 4 minutes.</span>
          <ArrowRight size={20} className="start__arrow" aria-hidden="true" />
        </button>
        <button type="button" className="start__choice" onClick={onBrowse}>
          <Target size={28} aria-hidden="true" />
          <strong>I know what I want</strong>
          <span>Pick a role from the list, check your skills if you like, and get your roadmap.</span>
          <ArrowRight size={20} className="start__arrow" aria-hidden="true" />
        </button>
      </div>

      {hasRoadmap && (
        <div className="journey__actions">
          <button type="button" className="btn btn--ghost" onClick={onOpenRoadmap}>Back to my roadmap</button>
        </div>
      )}
    </section>
  )
}
