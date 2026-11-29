import { useState } from 'react'
import { Link } from 'react-router-dom'
import './LandingPage.css'

// Illustrative routes for visitors; real roadmaps are built from each learner's skills.
const EXAMPLES = [
    {
        role: 'Backend developer',
        stops: [
            ['Java Fundamentals', 'Done'],
            ['SQL & PostgreSQL', 'You are here'],
            ['REST API Design', 'Next'],
            ['Java & Spring Boot Core', 'Later'],
        ],
    },
    {
        role: 'Frontend developer',
        stops: [
            ['HTML, CSS & Layouts', 'Done'],
            ['JavaScript Fundamentals', 'You are here'],
            ['TypeScript', 'Next'],
            ['React', 'Later'],
        ],
    },
    {
        role: 'Data scientist',
        stops: [
            ['Python for Data Analysis', 'Done'],
            ['SQL & PostgreSQL', 'You are here'],
            ['Machine Learning', 'Next'],
            ['Data Visualization', 'Later'],
        ],
    },
]

const STEPS = [
    ['Find your direction', 'Answer questions about how you like to work, or pick a role you already want.'],
    ['Show what you know', 'A short skill check means the roadmap skips what you can already do.'],
    ['Follow your route', 'Courses unlock in order, and your progress moves you along the line.'],
]

export default function LandingPage() {
    const [active, setActive] = useState(0)
    const example = EXAMPLES[active]

    return (
        <main className="landing">
            <section className="landing__hero">
                <div className="landing__intro">
                    <h1>See the route to the job you want</h1>
                    <p>
                        SkillHub checks what you already know and lays out the courses between you and your
                        next role, in order.
                    </p>
                    <div className="landing__actions">
                        <Link to="/register" className="btn btn--primary btn--lg">Create a free account</Link>
                        <Link to="/login" className="btn btn--secondary btn--lg">Sign in</Link>
                    </div>
                </div>

                <div className="landing__demo card">
                    <div className="landing__tabs" role="group" aria-label="Example routes">
                        {EXAMPLES.map((item, i) => (
                            <button key={item.role} type="button" aria-pressed={i === active} onClick={() => setActive(i)}>
                                {item.role}
                            </button>
                        ))}
                    </div>
                    <ol className="landing__route" key={example.role}>
                        {example.stops.map(([title, state], i) => (
                            <li
                                key={title}
                                className={`is-${state.split(' ')[0].toLowerCase()}`}
                                style={{ '--delay': `${i * 90}ms` }}
                            >
                                <span aria-hidden="true" />
                                <div>
                                    <strong>{title}</strong>
                                    <small>{state}</small>
                                </div>
                            </li>
                        ))}
                    </ol>
                    <p className="landing__caption">An example route. Yours depends on your skill check.</p>
                </div>
            </section>

            <section className="landing__steps">
                <h2>How it works</h2>
                <ol>
                    {STEPS.map(([title, text]) => (
                        <li key={title}>
                            <h3>{title}</h3>
                            <p>{text}</p>
                        </li>
                    ))}
                </ol>
            </section>

            <section className="landing__closing">
                <div>
                    <h2>Learn alongside people building things</h2>
                    <p>Join projects in Skill Exchange, trade what you know, and message your instructors.</p>
                </div>
                <Link to="/register" className="btn btn--lg landing__closing-btn">Start your route</Link>
            </section>
        </main>
    )
}
