import './Auth.css';

const STOPS = ['Find your career', 'Check your skills', 'Follow your roadmap', 'Build with others'];

export default function AuthLayout({
    title,
    subtitle,
    children
}) {

    return (
        <main className="auth-page">

            <div className="auth-container">

                <div className="auth-visual">
                    <h2>Learn the next thing, in the right order.</h2>
                    <ol className="auth-route">
                        {STOPS.map((stop) => (
                            <li key={stop}>{stop}</li>
                        ))}
                    </ol>
                </div>

                <div className="auth-form-section">

                    <div className="auth-form">

                        <h1>
                            {title}
                        </h1>

                        <p className="subtitle">
                            {subtitle}
                        </p>

                        {children}

                    </div>

                </div>

            </div>

        </main>
    );
}
