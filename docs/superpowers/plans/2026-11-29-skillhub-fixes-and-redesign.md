# SkillHub: fixes and redesign plan

Date: 2026-11-29. Look chosen: light and calm (deep teal, coral highlights, optional dark mode).

Order matters: the redesign sits on top of correct behaviour, so fixes come first.

## Phase 1: security and data exposure

- [x] Roadmap, enrollment and AI tutor endpoints require sign-in; remove the "use the first user" fallback.
- [x] Never serialise password hashes (`User`, certificates, badges).
- [x] Instructors see and change only their own courses and students; they cannot self-publish.
- [x] `/api/courses` writes are admin only.
- [x] Add the missing instructor "get one course" and "delete draft" endpoints (without them, editing a course loads a blank form and can overwrite it).

## Phase 2: consistent roadmaps

- [x] A skill check only updates the skills it actually asked about.
- [x] "Pick a language" keeps one chosen track required; the other tracks are optional and switchable.
- [x] Course choice depends only on the catalogue and the learner's levels, never on ratings or enrolment counts.
- [x] Prerequisite courses are included and ordered the same way every time.
- [x] Progress counts required courses only.
- [x] Locked / in progress / completed are calculated when the roadmap is read.
- [x] Two simultaneous "generate" requests cannot duplicate a roadmap.
- [x] Career skills with no course are listed instead of silently dropped.

## Phase 3: design system

- [x] One token file (colour, type, space, radius, shadow, motion), light by default with a dark toggle.
- [x] Replace hard-coded colours in CSS and inline styles with tokens.
- [x] Shared buttons, cards, fields, chips, progress, empty and error states.

## Phase 4: quiz to roadmap flow, then other pages

- [x] One flow for discovery, skill check and roadmap (remove the duplicate assessment page).
- [x] Interactive roadmap: track switcher, course timeline with detail, progress ring, clear next step.
- [x] Remove made-up data (fake scores, fake matches, fixed streak, fixed ratings).
- [x] Redesign landing, dashboard, sign-in, My learning and navigation; remaining pages take the new colours and type but keep their old layouts.
- [x] Split the JavaScript bundle by route.

## Verification

- Backend unit tests for each fix in phases 1 and 2 (48 pass). The existing `contextLoads` test connects to the configured database, so it was not run.
- 35 end-to-end checks against the real backend on a throwaway local PostgreSQL.
- Frontend: build, lint, `npm test`, screenshots, and one full browser journey against the local backend.

## Left for a decision

- Quiz and course-assessment results are reported by the browser, so certificates can be forged.
- Anyone can register as an instructor.
- Demo accounts (including admin) are seeded with a password written in the source.
- The instructor editor does not save lessons, quizzes, assignments or skills.
- No course teaches UI/UX Design, and the only course reaching the Python level a Data Analyst needs is Machine Learning Foundations.
