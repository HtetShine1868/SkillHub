import { useState } from 'react'
import { ArrowLeft, Search } from 'lucide-react'
import { getAllCareers } from '../../services/careerService'
import StateMessage from '../StateMessage'
import useLoad from './useLoad'

export default function CareerPicker({ onBack, onOpenCareer }) {
  const careers = useLoad(() => getAllCareers(), 'careers', 'The career list could not be loaded.')
  const [query, setQuery] = useState('')
  const [category, setCategory] = useState('All')

  if (careers.loading) return <StateMessage kind="loading" title="Loading careers" />
  if (careers.error) {
    return (
      <StateMessage
        kind="error"
        title="Careers did not load"
        action={<button type="button" className="btn btn--primary" onClick={careers.retry}>Try again</button>}
      >
        {careers.error}
      </StateMessage>
    )
  }

  const list = careers.data || []
  const categories = ['All', ...new Set(list.map((c) => c.category).filter(Boolean))]
  const needle = query.trim().toLowerCase()
  const visible = list.filter((c) =>
    (category === 'All' || c.category === category) &&
    (!needle || `${c.name} ${c.description}`.toLowerCase().includes(needle)))

  return (
    <section className="journey__section">
      <button type="button" className="btn btn--ghost btn--sm journey__back" onClick={onBack}>
        <ArrowLeft size={16} aria-hidden="true" /> Back
      </button>
      <header className="journey__heading">
        <h1>Choose a career</h1>
        <p>Pick the role you are working towards. You can keep two roadmaps at once.</p>
      </header>

      <div className="picker__tools">
        <label className="picker__search">
          <Search size={18} aria-hidden="true" />
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search careers"
            aria-label="Search careers"
          />
        </label>
        <div className="segmented" role="group" aria-label="Filter by area">
          {categories.map((name) => (
            <button
              key={name}
              type="button"
              aria-pressed={category === name}
              onClick={() => setCategory(name)}
            >
              {name}
            </button>
          ))}
        </div>
      </div>

      {visible.length === 0 ? (
        <StateMessage title="No careers match">Try a different word or area.</StateMessage>
      ) : (
        <ul className="picker__grid">
          {visible.map((career) => (
            <li key={career.id}>
              <button type="button" className="picker__card" onClick={() => onOpenCareer(career.id)}>
                <span className="picker__icon" aria-hidden="true">{career.icon}</span>
                <strong>{career.name}</strong>
                <small>{career.description}</small>
                <span className="chip">{career.category}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
