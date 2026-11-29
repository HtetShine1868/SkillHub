# -*- coding: utf-8 -*-
"""Condensed SkillHub report that matches the original Google Docs visual style."""
from pathlib import Path
import shutil

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table, TableStyle,
    KeepTogether, Flowable,
)

pdfmetrics.registerFont(TTFont("TNR", r"C:\Windows\Fonts\times.ttf"))
pdfmetrics.registerFont(TTFont("TNR-B", r"C:\Windows\Fonts\timesbd.ttf"))
pdfmetrics.registerFont(TTFont("TNR-I", r"C:\Windows\Fonts\timesi.ttf"))
pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))

SRC_FIGS = Path(r"c:\Users\User\Downloads\myProject\report_figures")
OUT1 = Path(r"c:\Users\User\Downloads\SkillHub_Project_Report_Gp1_40pages.pdf")
OUT2 = Path(r"c:\Users\User\Downloads\myProject\SkillHub_Project_Report_Gp1_40pages.pdf")

PAGE_W, PAGE_H = letter  # 612 x 792
LEFT = RIGHT = 72
TOP = 72
BOTTOM = 54
CONTENT_W = PAGE_W - LEFT - RIGHT  # 468

GRAY = colors.Color(0.851, 0.851, 0.851)
BLACK = colors.black

toc_entries = []


class TocHeading(Paragraph):
    def __init__(self, text, style, level=1):
        self._toc = text
        self._level = level
        Paragraph.__init__(self, text, style)

    def draw(self):
        toc_entries.append((self._level, self._toc, self.canv.getPageNumber()))
        Paragraph.draw(self)


def make_styles():
    return {
        "toc_title": ParagraphStyle(
            "toc_title", fontName="TNR-B", fontSize=14, leading=18,
            alignment=TA_CENTER, spaceBefore=24, spaceAfter=18),
        "toc_item": ParagraphStyle(
            "toc_item", fontName="TNR", fontSize=12, leading=24.7,
            alignment=TA_LEFT),
        "h1": ParagraphStyle(
            "h1", fontName="TNR-B", fontSize=14, leading=18,
            alignment=TA_LEFT, spaceBefore=0, spaceAfter=12),
        "h2": ParagraphStyle(
            "h2", fontName="TNR-B", fontSize=13, leading=16,
            alignment=TA_LEFT, spaceBefore=8, spaceAfter=4),
        "h3": ParagraphStyle(
            "h3", fontName="TNR-B", fontSize=12, leading=16,
            alignment=TA_LEFT, spaceBefore=10, spaceAfter=4),
        "body": ParagraphStyle(
            "body", fontName="TNR", fontSize=12, leading=19.5,
            alignment=TA_LEFT, spaceAfter=4),
        "bullet": ParagraphStyle(
            "bullet", fontName="TNR", fontSize=12, leading=19.5,
            alignment=TA_LEFT, leftIndent=18, bulletIndent=0,
            bulletFontName="Arial", bulletFontSize=12, spaceAfter=0),
        "caption": ParagraphStyle(
            "caption", fontName="TNR-I", fontSize=12, leading=16,
            alignment=TA_CENTER, spaceBefore=6, spaceAfter=12),
        "cell": ParagraphStyle(
            "cell", fontName="TNR", fontSize=12, leading=16, alignment=TA_LEFT),
        "cellh": ParagraphStyle(
            "cellh", fontName="TNR-B", fontSize=12, leading=16, alignment=TA_LEFT),
        "toc_num": ParagraphStyle(
            "toc_num", fontName="TNR", fontSize=12, leading=24.7,
            alignment=TA_RIGHT),
    }


STYLES = None


def h1(text):
    return TocHeading(text, STYLES["h1"], 1)


def h2(text):
    return Paragraph(text, STYLES["h2"])


def h3(text):
    return Paragraph(text, STYLES["h3"])


def P(text):
    return Paragraph(text, STYLES["body"])


def bullets(items):
    return [Paragraph(it, STYLES["bullet"], bulletText="●") for it in items]


def fig(name, caption, max_h=185):
    path = SRC_FIGS / name
    img = Image(str(path))
    iw, ih = img.imageWidth, img.imageHeight
    max_w = CONTENT_W
    scale = min(max_w / iw, max_h / ih)
    img.drawWidth = iw * scale
    img.drawHeight = ih * scale
    img.hAlign = "CENTER"
    return KeepTogether([Spacer(1, 8), img, Paragraph(caption, STYLES["caption"])])


def tbl(headers, rows, col_widths=None):
    cell, cellh = STYLES["cell"], STYLES["cellh"]
    data = [[Paragraph(h, cellh) for h in headers]]
    for r in rows:
        data.append([Paragraph(str(c), cell) for c in r])
    n = len(headers)
    widths = col_widths or [CONTENT_W / n] * n
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GRAY),
        ("FONTNAME", (0, 0), (-1, 0), "TNR-B"),
        ("FONTNAME", (0, 1), (-1, -1), "TNR"),
        ("FONTSIZE", (0, 0), (-1, -1), 12),
        ("TEXTCOLOR", (0, 0), (-1, -1), BLACK),
        ("GRID", (0, 0), (-1, -1), 1, BLACK),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("BACKGROUND", (0, 1), (-1, -1), colors.white),
    ]))
    t.hAlign = "LEFT"
    return t


def page_number(canv, doc):
    canv.saveState()
    canv.setFont("TNR", 10)
    canv.setFillColor(BLACK)
    canv.drawCentredString(PAGE_W / 2.0, 42, str(doc.page))
    canv.restoreState()


def build_story(toc_data=None):
    s = []

    # ----- TOC (same title style as original; two pages if needed) -----
    s.append(Paragraph("TABLE OF CONTENTS", STYLES["toc_title"]))
    s.append(Spacer(1, 8))
    toc_items = [
        "1. Introduction",
        "2. Problem Statement",
        "3. Project Objectives",
        "4. Scope of the Project",
        "5. Technologies Used",
        "6. System Overview",
        "7. System Architecture",
        "8. User Roles and Responsibilities",
        "9. Main System Workflow",
        "10. Module 1 - Account and Access",
        "11. Module 2 - Career Guidance",
        "12. Module 3 - Skills Check and Skill Profile",
        "13. Module 4 - Personal Roadmap",
        "14. Module 5 - Courses and Lessons",
        "15. Module 6 - Learning Support (AI Helper and Messaging)",
        "16. Module 7 - Progress, Certificates, and Badges",
        "17. Module 8 - Skill Exchange",
        "18. Module 9 - Instructor System",
        "19. Module 10 - Admin System",
        "20. Entity Relationship (ER) Design",
        "21. System Flowchart",
        "22. How All Modules Connect",
        "23. Detailed Use Case Scenarios",
        "24. Features Summary by Role",
        "25. Expected Benefits",
        "26. Testing and Validation Approach",
        "27. Limitations and Future Improvements",
        "28. Conclusion",
        "29. References / Tools Summary",
    ]
    page_map = {}
    if toc_data:
        for _lvl, text, page in toc_data:
            # map "1. INTRODUCTION" -> "1. Introduction"
            key = text.split(" ", 1)[0].rstrip(".")
            page_map[key] = page
    rows = []
    for item in toc_items:
        num = item.split(".", 1)[0]
        pg = str(page_map.get(num, ""))
        rows.append([
            Paragraph(item, STYLES["toc_item"]),
            Paragraph(pg, STYLES["toc_num"]),
        ])
    toc_table = Table(rows, colWidths=[CONTENT_W - 36, 36])
    toc_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
    ]))
    s.append(toc_table)
    s.append(PageBreak())

    # 1
    s.append(h1("1. INTRODUCTION"))
    s.append(h2("1.1 Project Background"))
    s.append(P(
        "In today's digital world, many students and career changers want to enter technology fields "
        "such as software development, data science, cloud computing, and related areas. Online "
        "learning platforms provide many courses, but learners still struggle with important questions:"))
    s.extend(bullets([
        "Which career should I choose?",
        "What skills do I already have?",
        "What should I learn next?",
        "How can I follow a clear plan instead of random courses?",
        "How can I get help when I am stuck?",
        "How can I prove what I completed?",
    ]))
    s.append(Spacer(1, 8))
    s.append(P(
        "SkillHub was developed to solve these problems by combining career guidance, skill "
        "assessment, personalized learning roadmaps, course learning, support tools, certificates, "
        "and peer collaboration in one system."))
    s.append(h2("1.2 What is SkillHub?"))
    s.append(P(
        "SkillHub is a career-guided personalized learning platform. It is a full-stack web system with:"))
    s.extend(bullets([
        "A frontend (user interface) for learners, instructors, and admins",
        "A backend (server application) that processes business logic and security",
        "A database that stores users, careers, skills, courses, progress, certificates, and related data",
    ]))
    s.append(Spacer(1, 8))
    s.append(P("SkillHub does more than list courses. It connects:"))
    s.extend(bullets([
        "Career goals",
        "Required skills",
        "Learner skill levels",
        "Personal roadmaps",
        "Courses and lessons",
        "Help tools (AI assistant and instructor chat)",
        "Certificates and badges",
        "Peer practice through Skill Exchange",
    ]))
    s.append(h2("1.3 Guiding Idea of the System"))
    s.append(P("The system is designed around one clear idea:"))
    s.append(P("Careers need skills. Learning builds skills. Progress unlocks the next step."))
    s.append(P(
        "This means every major feature supports a continuous growth cycle rather than disconnected "
        "course browsing."))
    s.append(h2("1.4 Importance of the Project"))
    s.append(P("This project is important because it shows how a practical learning platform can:"))
    s.extend(bullets([
        "Guide undecided learners toward suitable careers.",
        "Measure current ability before recommending content.",
        "Build personal learning plans based on skill gaps.",
        "Support instructors in creating and managing courses.",
        "Allow admins to control quality and platform structure.",
        "Combine learning, messaging, AI support, and recognition in one product.",
    ]))

    # 2
    s.append(h1("2. PROBLEM STATEMENT"))
    s.append(h2("2.1 Existing Problems in Online Learning"))
    s.append(P("Traditional online learning platforms often have these weaknesses:"))
    s.append(P("1. No clear career starting point. Learners browse courses randomly without knowing which career they are aiming for."))
    s.append(P("2. No reliable skill measurement. Learners do not know their real skill level for a target career."))
    s.append(P("3. No personal gap analysis. Learners do not clearly see which skills are missing."))
    s.append(P("4. Generic learning paths. Most platforms recommend the same path to everyone, even when skill levels differ."))
    s.append(P("5. Weak support while studying. When learners get stuck, they often have little immediate help."))
    s.append(P("6. Weak proof of completion. Progress may not produce clear certificates or achievement records."))
    s.append(P("7. Limited peer practice. Learning is often lonely, with little teamwork or project collaboration."))
    s.append(P("8. Unclear content quality control. Instructor content may be published without a strong approval process."))
    s.append(P("9. Difficulty finding the right skill partner. Learners may have skills they can share, but struggle to find suitable people who need those skills."))
    s.append(h2("2.2 Consequences of These Problems"))
    s.append(P("Because of the problems above, learners may:"))
    s.extend(bullets([
        "Waste time on unrelated courses",
        "Skip important foundations",
        "Feel confused and demotivated",
        "Fail to finish learning paths",
        "Have no clear proof of achievement",
        "Miss opportunities to share skills with others and learn through practical knowledge exchange",
    ]))
    s.append(h2("2.3 How SkillHub Solves the Problem"))
    s.append(P(
        "SkillHub solves these issues by guiding each learner through a structured journey: Career "
        "choice to Skills check to Skill gaps to Personal roadmap to Courses and lessons to Help and "
        "support to Completion to Certificates to Next step to Skill exchange and collaboration."))
    s.append(P(
        "At the same time, instructors create teaching content, and admins maintain careers, skills, "
        "questions, and quality control. This creates a complete learning ecosystem rather than a "
        "simple course catalog."))

    # 3
    s.append(h1("3. PROJECT OBJECTIVES"))
    s.append(h2("3.1 General Objective"))
    s.append(P(
        "To design and to develop a full-stack career-guided learning platform that helps users "
        "discover or select a career, assess skills, generate a personal roadmap, learn through "
        "courses, receive support, earn certificates, and collaborate with peers."))
    s.append(h2("3.2 Specific Objectives"))
    s.extend(bullets([
        "To develop a secure registration and login system for Learners, Instructors, and Admins.",
        "To implement career discovery for undecided users and career browsing for decided users.",
        "To implement a skills check that estimates learner skill levels for a selected career.",
        "To automatically identify skill gaps between career requirements and learner ability.",
        "To generate a personalized roadmap of recommended courses.",
        "To provide course enrollment, lesson learning, progress tracking, and course completion.",
        "To provide an AI study helper for lesson support.",
        "To provide instructor-learner messaging with notifications.",
        "To issue certificates and badges after eligible course completion.",
        "To provide Skill Exchange for collaborative learning projects.",
        "To allow instructors to create, edit, and submit courses for approval.",
        "To allow admins to manage users, careers, skills, questions, courses, reviews, and projects.",
        "To use modern web technologies to build a maintainable frontend and backend system.",
    ]))
    s.append(h2("3.3 Learning Outcomes Demonstrated by This Project"))
    s.append(P("This project demonstrates the ability to:"))
    s.extend(bullets([
        "Analyze a real learning problem and design a solution",
        "Separate system roles and permissions clearly",
        "Design end-to-end user workflows",
        "Implement frontend and backend integration",
        "Store and manage structured application data",
        "Combine multiple modules into one coherent product",
    ]))

    # 4
    s.append(h1("4. SCOPE OF THE PROJECT"))
    s.append(h2("4.1 In Scope"))
    s.append(P("The project includes:"))
    s.append(h3("Functional Scope"))
    s.extend(bullets([
        "User registration and authentication",
        "Role-based access for Learner, Instructor, and Admin",
        "Career discovery and career selection",
        "Skills assessment and skill profile creation",
        "Personalized roadmap generation",
        "Course catalog, enrollment, and lessons",
        "Course completion, ratings, and reviews",
        "AI lesson assistant",
        "Chat messaging and unread notifications",
        "Certificates and badges",
        "Skill Exchange project collaboration",
        "Instructor course authoring and submission",
        "Admin content and platform management",
        "Initial seeded careers, skills, questions, and courses",
    ]))
    s.append(h3("Technical Scope"))
    s.extend(bullets([
        "React-based frontend web application",
        "Spring Boot backend REST API",
        "PostgreSQL database",
        "JWT-based authentication and optional Google login",
        "Role-based route and API protection",
    ]))
    s.append(h2("4.2 Out of Scope"))
    s.append(P("The following are outside the main current scope or only partially covered:"))
    s.extend(bullets([
        "Native mobile applications (iOS/Android apps)",
        "Fully advanced proctored examination systems",
        "Heavy payment/subscription billing",
        "Very advanced recommendation AI beyond current assessment/roadmap logic",
    ]))
    s.append(h2("4.3 Assumptions"))
    s.extend(bullets([
        "Users have internet access and a modern web browser.",
        "Admins will maintain careers, skills, and questions.",
        "Instructors will create meaningful course content.",
        "Learners will complete skills checks honestly for better roadmap quality.",
    ]))

    # 5
    s.append(h1("5. TECHNOLOGIES USED"))
    s.append(P("This section explains the main technologies used to build SkillHub and why they were chosen."))
    s.append(h2("5.1 Technology Stack Overview"))
    s.append(tbl(
        ["Layer", "Technology", "Purpose"],
        [
            ["Frontend", "React.js", "Build interactive user interface pages"],
            ["Frontend build tool", "Vite", "Fast development server and production build"],
            ["Frontend routing", "React Router DOM", "Page navigation and protected routes"],
            ["Frontend HTTP client", "Axios", "Call backend APIs"],
            ["Frontend UI helpers", "Lucide icons, Framer Motion", "Icons and smooth interface motion"],
            ["Backend", "Spring Boot (Java)", "Business logic, APIs, security"],
            ["Backend security", "Spring Security + JWT", "Login protection and role control"],
            ["Backend OAuth", "Spring OAuth2 Client", "Optional Google sign-in"],
            ["Backend data access", "Spring Data JPA / Hibernate", "Save and read database records"],
            ["Database", "PostgreSQL", "Store users, careers, courses, progress, etc."],
            ["AI support", "Google Gemini API", "Lesson study helper responses"],
            ["Project build (backend)", "Maven / Maven Wrapper", "Dependency management and running backend"],
            ["Language (backend)", "Java 21", "Backend programming language"],
            ["Language (frontend)", "JavaScript (React)", "Frontend programming language"],
        ]))
    s.append(h2("5.2 Frontend Technologies (Detailed)"))
    s.append(P(
        "React is used to create reusable interface components such as navigation bars, dashboards, "
        "forms, lesson pages, and chat panels. Vite is the frontend development and build tool. React "
        "Router manages page paths and protected pages based on login and role. Axios sends requests "
        "to the backend (login, load courses, submit assessment, generate roadmap, send messages). "
        "Lucide React provides icons and Framer Motion provides simple animations."))
    s.append(h2("5.3 Backend Technologies (Detailed)"))
    s.append(P(
        "Spring Boot is the main backend framework. It provides REST APIs for register and login, "
        "career matches, skills-check grading, roadmap generation, enrollments and certificates, chat "
        "messages, and admin/instructor operations."))
    s.append(P(
        "Spring Security protects private APIs. After login, the system issues a JWT stored in an "
        "HTTP-only cookie. This supports role-based access for Learner, Instructor, and Admin. "
        "Spring OAuth2 Client allows optional Google account login. Spring Data JPA and Hibernate "
        "map Java objects to database tables. Validation annotations check incoming data; Jackson "
        "converts JSON; Lombok reduces repetitive backend code."))
    s.append(h2("5.4 Database Technology"))
    s.append(P("PostgreSQL is used as the main relational database. It stores:"))
    s.extend(bullets([
        "User accounts and roles",
        "Skills and careers",
        "Career-skill requirements",
        "Discovery and assessment questions",
        "Courses, lessons, and reviews",
        "Enrollments and lesson progress",
        "Roadmap items",
        "Certificates and badges",
        "Chat messages",
        "Skill Exchange projects and requests",
    ]))
    s.append(Spacer(1, 8))
    s.append(P(
        "In this project setup, PostgreSQL can be hosted through a cloud Postgres provider (for "
        "example Supabase-hosted PostgreSQL), while the application uses standard database "
        "connection settings."))
    s.append(h2("5.5 AI Technology"))
    s.append(P(
        "The AI study helper uses Google Gemini to answer learner questions about the current lesson. "
        "The backend sends lesson context and the learner's question, then returns a helpful "
        "explanation, example, summary, or hint. If the AI key is unavailable, the system can fall "
        "back to a basic local response so learning support does not fully break."))
    s.append(h2("5.6 Development and Project Tools"))
    s.append(tbl(
        ["Tool", "Use in project"],
        [
            ["Visual Studio Code / Cursor", "Writing and editing code"],
            ["Node.js + npm", "Frontend package installation and scripts"],
            ["Maven Wrapper (mvnw)", "Running and building Spring Boot backend"],
            ["Git / GitHub", "Version control and project sharing"],
            ["Browser DevTools", "Frontend testing and debugging"],
            [".env configuration", "Keep secrets (database password, API keys) out of source code"],
            ["Startup scripts (start-all.ps1 / .bat)", "Start backend and frontend together"],
        ],
        [CONTENT_W * 0.42, CONTENT_W * 0.58]))
    s.append(h2("5.7 High-Level Technical Flow"))
    s.extend(bullets([
        "Browser (React Frontend)",
        "HTTPS / API requests (Axios)",
        "Spring Boot Backend (Java)",
        "Security check (JWT / roles)",
        "Business Services (Career, Assessment, Roadmap, Enrollment, Chat, AI, Admin...)",
        "PostgreSQL Database",
    ]))

    # 6
    s.append(h1("6. SYSTEM OVERVIEW"))
    s.append(h2("6.1 System Purpose"))
    s.append(P(
        "SkillHub is designed as a complete learning journey platform. Its purpose is to help a "
        "learner move from career confusion to structured skill growth."))
    s.append(h2("6.2 Main Capabilities"))
    s.append(P("SkillHub provides:"))
    s.extend(bullets([
        "Career discovery and career selection",
        "Skills assessment and gap detection",
        "Personalized roadmap generation",
        "Course and lesson learning",
        "AI and instructor support",
        "Progress tracking and certificates",
        "Peer collaboration through Skill Exchange",
        "Instructor content creation",
        "Admin quality and structure control",
    ]))
    s.append(h2("6.3 Difference From a Normal Course Website"))
    s.append(tbl(
        ["Normal course website", "SkillHub"],
        [
            ["Random browsing", "Career goal first"],
            ["Weak personalization", "Roadmap based on skill gaps"],
            ["Same path for everyone", "Different path per learner"],
            ["Limited support", "AI helper + instructor chat"],
            ["Weak completion proof", "Certificates and badges"],
            ["Little peer practice", "Skill Exchange projects"],
        ]))
    s.append(h2("6.4 Questions Answered by SkillHub"))
    s.append(tbl(
        ["Question", "System answer"],
        [
            ["What career am I aiming for?", "Career discovery or career browsing"],
            ["What can I already do?", "Skills check and skill profile"],
            ["What should I learn next?", "Personal roadmap and course recommendations"],
            ["How do I prove I finished?", "Certificates, badges, and progress records"],
        ]))

    # 7
    s.append(h1("7. SYSTEM ARCHITECTURE"))
    s.append(h2("7.1 Architecture Style"))
    s.append(P("SkillHub uses a three-tier style architecture:"))
    s.extend(bullets([
        "Presentation Layer (Frontend) - what users see and click",
        "Application Layer (Backend) - business rules, security, APIs",
        "Data Layer (Database) - permanent storage",
    ]))
    s.append(h2("7.2 Frontend Structure"))
    s.append(P("The frontend is organized by pages and shared components, including:"))
    s.extend(bullets([
        "Public pages (landing, login, register)",
        "Learner pages (dashboard, career, assessment, roadmap, courses, lessons, certificates, chat, skill exchange)",
        "Instructor pages (dashboard, course editor, messages)",
        "Admin pages (users, careers, skills, questions, courses, reviews, projects, stats)",
        "Shared contexts for authentication and chat notifications",
    ]))
    s.append(h2("7.3 Backend Structure"))
    s.append(P("The backend is organized by feature domains, such as:"))
    s.extend(bullets([
        "Auth and security",
        "Career and discovery",
        "Assessment",
        "Roadmap",
        "Courses and lessons",
        "Enrollment and certificates",
        "Chat",
        "AI tutor",
        "Skill Exchange",
        "Instructor services",
        "Admin services",
        "Data initializer for starter content",
    ]))
    s.append(h2("7.4 Security Architecture"))
    s.append(P("1. User login with email/password or Google."))
    s.append(P("2. Backend verifies identity and creates a secure session token (JWT)."))
    s.append(P("3. Token is stored in a protected browser cookie."))
    s.append(P("4. Later requests are checked for valid login."))
    s.append(P("5. Role checks decide whether the user can access learner, instructor, or admin features."))
    s.append(h2("7.5 Deployment / Run Model"))
    s.append(P("For local project use:"))
    s.extend(bullets([
        "Backend runs as a Spring Boot application (commonly on port 8080).",
        "Frontend runs as a Vite React app (commonly on port 5173).",
        "Both can be started using project startup scripts after environment values are loaded.",
    ]))

    # 8
    s.append(h1("8. USER ROLES AND RESPONSIBILITIES"))
    s.append(h2("8.1 Learner (Student)"))
    s.append(P("Learners are the primary users."))
    s.append(h3("Goals"))
    s.extend(bullets([
        "Find or confirm a career",
        "Learn missing skills",
        "Complete courses",
        "Earn recognition",
        "Practice with peers",
    ]))
    s.append(h3("Key Actions"))
    s.extend(bullets([
        "Register / sign in",
        "Use Career hub",
        "Take skills check",
        "Follow roadmap",
        "Enroll and study courses",
        "Use AI helper and messaging",
        "Track My Learning",
        "View certificates",
        "Join Skill Exchange",
    ]))
    s.append(h3("Main Menu Areas"))
    s.append(P("Dashboard, Career, Courses, My Learning, Messages, Skill Exchange, Certificates, Profile"))
    s.append(h2("8.2 Instructor"))
    s.append(P("Instructors create teaching content and support learners."))
    s.append(h3("Goals"))
    s.extend(bullets([
        "Publish useful courses",
        "Help learners who ask questions",
        "Improve content using feedback",
    ]))
    s.append(h3("Key Actions"))
    s.extend(bullets([
        "Create and edit courses/lessons",
        "Submit courses for approval",
        "Reply to learner messages",
        "Monitor course stats",
    ]))
    s.append(P("Boundaries: Instructors do not fully control careers, global skills, or platform-wide user management."))
    s.append(h2("8.3 Admin"))
    s.append(P("Admins maintain structure and quality."))
    s.append(h3("Goals"))
    s.extend(bullets([
        "Keep careers and skills accurate",
        "Keep questions useful",
        "Approve quality courses",
        "Keep community content safe",
    ]))
    s.append(h3("Key Actions"))
    s.extend(bullets([
        "Manage users",
        "Manage skills and careers",
        "Manage discovery and assessment questions",
        "Approve/reject courses",
        "Moderate reviews and Skill Exchange projects",
        "View platform stats",
    ]))
    s.append(h2("8.4 Role Collaboration Model"))
    s.extend(bullets([
        "Admin builds the structure (careers, skills, questions, approvals)",
        "Instructor fills the structure (courses and lessons)",
        "Learner walks the path (career to skills check to roadmap to learning to certificates)",
    ]))

    # 9
    s.append(h1("9. MAIN SYSTEM WORKFLOW"))
    s.append(h2("9.1 End-to-End Learner Flow"))
    s.extend(bullets([
        "Create account / Sign in",
        "Open Dashboard",
        "Open Career",
        "Find my career or I already know my career",
        "Get suggestions / Browse and select",
        "Take skills check",
        "Create skill profile",
        "Identify skill gaps",
        "Generate personal roadmap",
        "Enroll in recommended courses",
        "Study lessons (AI helper / instructor chat)",
        "Complete course",
        "Rate and review",
        "Earn certificate / badge",
        "Roadmap updates",
        "Next course unlocks",
    ]))
    s.append(h2("9.2 Side Paths Available Anytime"))
    s.extend(bullets([
        "Browse full course catalog",
        "Change career later",
        "Open Messages",
        "Join Skill Exchange",
        "Check Certificates / Profile",
        "Continue unfinished courses from My Learning",
    ]))
    s.append(h2("9.3 Why Order Matters"))
    s.append(P("Random course browsing can still teach useful topics, but it often creates:"))
    s.extend(bullets([
        "Weak foundations",
        "Unrelated learning",
        "Slow career progress",
    ]))
    s.append(Spacer(1, 8))
    s.append(P("SkillHub's recommended order is: Goal to Current level to Plan to Learning to Proof to Next step."))

    # 10
    s.append(h1("10. MODULE 1 - ACCOUNT AND ACCESS"))
    s.append(h2("10.1 Purpose"))
    s.append(P("This module manages identity, login, and role-based entry into the correct part of the system."))
    s.append(h2("10.2 Registration"))
    s.append(P("During registration, a user generally:"))
    s.extend(bullets([
        "Chooses role path (Learner or Instructor).",
        "Enters full name.",
        "Enters email.",
        "Creates password and confirmation.",
        "Submits the form.",
    ]))
    s.append(Spacer(1, 8))
    s.append(P(
        "After success, the account is created in the database, a role is assigned, and the user can "
        "sign in immediately (for normal learner/instructor registration). Optional profile details "
        "such as bio or profile picture can be completed later."))
    s.append(h2("10.3 Sign-In"))
    s.append(P("Sign-in supports email and password, plus optional Google sign-in. After successful authentication:"))
    s.append(tbl(
        ["Role", "Landing area"],
        [
            ["Learner", "Learner dashboard"],
            ["Instructor", "Instructor dashboard"],
            ["Admin", "Admin panel"],
        ]))
    s.append(h2("10.4 Technical Notes for This Module"))
    s.extend(bullets([
        "Backend auth endpoints handle register, login, current user info, and logout.",
        "JWT cookie supports authenticated requests.",
        "Frontend auth context keeps login state available across pages.",
        "Protected routes prevent unauthorized page access.",
    ]))
    s.append(h2("10.5 Dashboard and Profile"))
    s.append(P(
        "Dashboard shows current journey status and next actions, such as career goal, roadmap "
        "progress, current course, and continue-learning shortcuts. Profile shows personal identity "
        "and account details, and can display achievements such as certificates and badges."))

    # 11
    s.append(h1("11. MODULE 2 - CAREER GUIDANCE"))
    s.append(h2("11.1 Purpose"))
    s.append(P(
        "Career guidance sets the target before learning begins. Without a career target, a roadmap "
        "has no clear destination."))
    s.append(h2("11.2 Career Hub Design"))
    s.append(P("The Career area presents two clear options so every learner has a suitable entry path."))
    s.append(fig("p24_img1.png", "Figure 11.1 Career Guidance", 185))
    s.append(h3("Option A - Find My Career"))
    s.append(P("For undecided learners. Detailed process:"))
    s.extend(bullets([
        "Learner answers interest questions.",
        "Each answer supports some careers more than others.",
        "System calculates match scores.",
        "Ranked career suggestions are displayed.",
        "Learner compares options and selects one.",
        "System continues to skills check for that career.",
    ]))
    s.append(Spacer(1, 8))
    s.append(P("Question themes may include preferred work type, daily activities, desired impact, and comfort with logic, visual design, statistics, or automation."))
    s.append(h3("Option B - I Know My Career"))
    s.append(P("For decided learners. Detailed process:"))
    s.extend(bullets([
        "Browse career list.",
        "Open career detail page.",
        "Review description, responsibilities, and required skills.",
        "Confirm career.",
        "Continue to skills check.",
    ]))
    s.append(h2("11.3 Example Careers in the System"))
    s.extend(bullets([
        "Backend Developer",
        "Frontend Developer",
        "Full Stack Engineer",
        "Data Scientist",
        "DevOps Engineer",
        "Cloud Architect",
        "Machine Learning Engineer",
        "Mobile Developer",
    ]))
    s.append(h2("11.4 Career Detail Information"))
    s.append(P("A career page typically includes career name and category, description of the role, responsibilities, and required skills with importance levels."))
    s.append(h2("11.5 Technical Notes for This Module"))
    s.extend(bullets([
        "Careers and career-skill relationships are stored in the database.",
        "Discovery questions contain weighted options linked to careers.",
        "Match calculation ranks careers by accumulated weights and normalized scores.",
        "Admin interfaces allow updating careers and discovery questions.",
    ]))
    s.append(h2("11.6 Changing Career Later"))
    s.append(P(
        "Learners may change career goals later. In that case a new skills check should be taken and "
        "a new roadmap can be generated. Previous completed courses remain in history, but "
        "recommendations adapt to the new goal."))

    # 12
    s.append(h1("12. MODULE 3 - SKILLS CHECK AND SKILL PROFILE"))
    s.append(h2("12.1 Purpose"))
    s.append(P("The skills check estimates how ready a learner is for the selected career."))
    s.append(h2("12.2 Why This Module Is Critical"))
    s.append(P("If SkillHub recommended courses without measuring ability:"))
    s.extend(bullets([
        "Advanced learners would waste time on basics.",
        "Beginners would be overwhelmed by advanced content.",
    ]))
    s.append(h2("12.3 Question Types"))
    s.append(tbl(
        ["Type", "Description", "Example use"],
        [
            ["Self-rating", "Learner selects experience level", "Beginner to Advanced"],
            ["Knowledge / understanding", "Multiple-choice checks", "Verify real understanding"],
        ]))
    s.append(P("Questions are selected according to the skills required by the chosen career."))
    s.append(h2("12.4 Result Processing (Written Detail)"))
    s.append(P("After submission, the system:"))
    s.extend(bullets([
        "Groups answers by skill.",
        "Uses self-rating values and knowledge correctness.",
        "Estimates a final level per skill.",
        "Saves or updates the learner's skill profile.",
    ]))
    s.append(Spacer(1, 8))
    s.append(P("This profile becomes the learner's current ability map for roadmap generation."))
    s.append(h2("12.5 Skill Gap Definition"))
    s.append(P(
        "A skill gap exists when: Required career level > Current learner level. Larger and more "
        "important gaps usually receive higher priority in planning."))
    s.append(h2("12.6 Technical Notes for This Module"))
    s.extend(bullets([
        "Assessment questions are linked to skills in the database.",
        "Backend assessment services grade answers and write user-skill records.",
        "Admins can manage assessment questions through the admin panel.",
        "Seed data includes self-rating and knowledge questions for key skills.",
    ]))
    s.append(fig("p28_img1.png", "Figure 12.1 Skill Check and Skill Profile", 185))

    # 13
    s.append(h1("13. MODULE 4 - PERSONAL ROADMAP"))
    s.append(h2("13.1 Purpose"))
    s.append(P("The personal roadmap converts skill gaps into an ordered learning plan."))
    s.append(h2("13.2 Why Roadmaps Differ Between Users"))
    s.append(P("Roadmaps are personal because:"))
    s.extend(bullets([
        "Different careers require different skills.",
        "Different learners have different starting levels.",
        "Different gaps need different courses and sequences.",
    ]))
    s.append(h2("13.3 Roadmap Generation Steps (Detailed)"))
    s.extend(bullets([
        "Load selected career requirements.",
        "Load learner skill profile.",
        "Compute gaps.",
        "Find courses that teach the missing/weak skills.",
        "Order courses using prerequisites where needed.",
        "Save roadmap items with statuses.",
        "Display plan to the learner.",
    ]))
    s.append(h2("13.4 Roadmap Item States"))
    s.append(tbl(
        ["State", "Meaning"],
        [
            ["Locked", "Earlier required step not finished"],
            ["Available", "Ready to begin"],
            ["In progress", "Learner already enrolled and studying"],
            ["Completed", "Finished successfully"],
        ]))
    s.append(h2("13.5 What Learners See"))
    s.extend(bullets([
        "Career linked to the roadmap",
        "Overall completion percentage",
        "Ordered course steps",
        "Recommendation reason (for example, closing a specific skill gap)",
        "Start / Continue actions",
    ]))
    s.append(h2("13.6 Roadmap Updates Over Time"))
    s.append(P(
        "When a course is completed, the related roadmap item becomes completed, progress "
        "percentage increases, the next locked item may unlock, and the learner receives a clear "
        "next action."))
    s.append(h2("13.7 Technical Notes for This Module"))
    s.extend(bullets([
        "Roadmap service compares user skills and career skills.",
        "Course-skill mappings help select relevant courses.",
        "Enrollment progress syncs with roadmap item status.",
    ]))
    s.append(fig("p30_img1.png", "Figure 13.1 Personal RoadMap", 185))

    # 14
    s.append(h1("14. MODULE 5 - COURSES AND LESSONS"))
    s.append(h2("14.1 Purpose"))
    s.append(P("Courses and lessons deliver the actual learning content that closes skill gaps."))
    s.append(h2("14.2 Course Discovery"))
    s.append(P("Learners can find courses from:"))
    s.extend(bullets([
        "Personal roadmap recommendations",
        "Full course catalog",
        "Dashboard continue actions",
        "My Learning page",
    ]))
    s.append(Spacer(1, 8))
    s.append(P("Course cards typically show title, category, difficulty, duration, rating, and short description."))
    s.append(h2("14.3 Course Page Details"))
    s.append(P("A course page generally includes full description, difficulty and estimated duration, skills related to the course, lesson list, reviews and ratings, and an Enroll / Continue button."))
    s.append(h2("14.4 Lesson Learning Experience"))
    s.append(P(
        "After enrollment, learners open lessons that may include explanations, examples, practical "
        "demonstrations, and estimated study time. Learners can move sequentially or jump via lesson "
        "navigation, then continue later from saved progress."))
    s.append(h2("14.5 Enrollment and Completion Logic"))
    s.append(P("Important actions include:"))
    s.extend(bullets([
        "Enroll in a course",
        "Mark lessons complete",
        "Complete the full course",
        "Optionally submit a course assessment",
        "Write a rating/review",
    ]))
    s.append(Spacer(1, 8))
    s.append(P(
        "A dedicated complete-course action is important because learners may skip around lessons. "
        "Completing the whole course ensures progress and certificate issuance remain reliable."))
    s.append(h2("14.6 My Learning"))
    s.append(P("My Learning acts as a personal library of in-progress courses, completed courses, and quick continue shortcuts."))
    s.append(h2("14.7 Technical Notes for This Module"))
    s.extend(bullets([
        "Course and lesson data are stored relationally.",
        "Enrollment records track progress percentage and completion.",
        "Lesson progress records support fine-grained completion tracking.",
        "Review APIs store ratings and written feedback.",
        "Instructor and admin tools manage course lifecycle (draft to pending to published/rejected).",
    ]))
    s.append(fig("p33_img1.png", "Figure 14.1 Courses and Lessons", 185))

    # 15
    s.append(h1("15. MODULE 6 - LEARNING SUPPORT (AI HELPER AND MESSAGING)"))
    s.append(h2("15.1 Purpose"))
    s.append(P("Support tools reduce frustration and help learners continue when they get stuck."))
    s.append(h2("15.2 AI Study Helper (Detailed)"))
    s.append(P("During lesson study, learners can ask the AI helper for:"))
    s.extend(bullets([
        "Simpler explanation",
        "Examples",
        "Lesson summary",
        "Clarification of a difficult part",
        "Practice questions",
        "Hints without full answers",
    ]))
    s.append(Spacer(1, 8))
    s.append(P(
        "The helper uses the current lesson context so responses stay relevant. Backend AI service "
        "communicates with Google Gemini using the lesson title/content and user prompt. Environment "
        "configuration stores the API key securely."))
    s.append(h2("15.3 Instructor Messaging (Detailed)"))
    s.append(P(
        "Learners can message instructors for human support. Typical needs include concept "
        "clarification, course-specific advice, and motivation or mentoring questions. Messaging is "
        "available from learning pages and from a dedicated Messages area."))
    s.append(h2("15.4 Notifications"))
    s.append(P("To avoid missed replies, SkillHub provides:"))
    s.extend(bullets([
        "Unread counters in navigation",
        "Toast-style alerts",
        "Optional notification sound",
    ]))
    s.append(Spacer(1, 8))
    s.append(P(
        "Seen state is tracked so notifications clear after conversations are opened. Chat uses REST "
        "APIs with frontend polling for near-real-time unread updates."))
    s.append(h2("15.5 Choosing Support Type"))
    s.append(tbl(
        ["Need", "Recommended support"],
        [
            ["Quick rephrase or example", "AI helper"],
            ["Summary of current lesson", "AI helper"],
            ["Personal judgment / mentoring", "Instructor message"],
            ["Course-specific human help", "Instructor message"],
        ]))
    s.append(fig("p36_img1.png", "Figure 15.1 Learning Support", 185))

    # 16
    s.append(h1("16. MODULE 7 - PROGRESS, CERTIFICATES, AND BADGES"))
    s.append(h2("16.1 Purpose"))
    s.append(P("This module makes learning progress visible and provable."))
    s.append(h2("16.2 Progress Tracking Dimensions"))
    s.append(P("Learners can track:"))
    s.extend(bullets([
        "Lesson-level progress",
        "Course-level progress",
        "Roadmap-level progress",
        "Historical completed learning",
    ]))
    s.append(h2("16.3 Certificates"))
    s.append(P(
        "When a learner completes an eligible course, SkillHub can issue a certificate. A certificate "
        "represents course enrollment, successful completion, and a system-recorded achievement. "
        "Certificates are available in the Certificates area and may also appear in profile-related views."))
    s.append(h2("16.4 Badges"))
    s.append(P("Badges provide lighter recognition for achievements and milestones. They support motivation in addition to formal certificates."))
    s.append(h2("16.5 Completion-to-Recognition Flow"))
    s.extend(bullets([
        "Learner finishes lessons / completes course.",
        "System records completion.",
        "Certificate and/or badge can be issued.",
        "Learner may rate and review the course.",
        "Roadmap status updates for next steps.",
    ]))
    s.append(h2("16.6 Technical Notes"))
    s.extend(bullets([
        "Enrollment completion logic issues certificate/badge records.",
        "A dedicated complete-course endpoint helps avoid missing certificates when lessons were completed out of order.",
        "Frontend waits for completion before loading certificate display to reduce timing issues.",
    ]))
    s.append(fig("p38_img1.png", "Figure 16.1 Progress, Certificates, Badges", 185))

    # 17
    s.append(h1("17. MODULE 8 - SKILL EXCHANGE"))
    s.append(h2("17.1 Purpose"))
    s.append(P("Skill Exchange adds collaborative practice. Courses teach concepts; projects help learners apply skills with peers."))
    s.append(h2("17.2 Learner Capabilities"))
    s.extend(bullets([
        "Browse recruiting projects",
        "View required skills, level, duration, and team size",
        "Create projects",
        "Apply to join",
        "Approve/reject join requests (owners)",
        "Comment and discuss",
        "Track own projects and requests",
    ]))
    s.append(h2("17.3 Example Project Types"))
    s.extend(bullets([
        "Team learning website project",
        "Cloud setup practice group",
        "Data analysis mini-project",
        "Open learning-tool improvement project",
    ]))
    s.append(h2("17.4 Place in Overall Journey"))
    s.append(P("Recommended pattern: Learn concept in a course to practice in Skill Exchange to return to roadmap for next skill."))
    s.append(h2("17.5 Technical Notes"))
    s.extend(bullets([
        "Projects, members, join requests, and comments are stored as related records.",
        "Admin moderation supports approve/flag/delete actions.",
        "Seed data can include sample projects for demonstration.",
    ]))
    s.append(fig("p40_img1.png", "Figure 17.1 Skill Exchange", 185))

    # 18
    s.append(h1("18. MODULE 9 - INSTRUCTOR SYSTEM"))
    s.append(h2("18.1 Purpose"))
    s.append(P("Enable instructors to create quality learning content and support enrolled/contacting learners."))
    s.append(h2("18.2 Instructor Dashboard Details"))
    s.append(P("Instructors can monitor:"))
    s.extend(bullets([
        "Total courses",
        "Draft / pending / published / rejected counts",
        "Enrollment numbers",
        "Average ratings",
        "Recent reviews",
    ]))
    s.append(h2("18.3 Course Authoring Details"))
    s.append(P("Instructors provide:"))
    s.append(h3("Basic Information"))
    s.extend(bullets(["Title", "Descriptions", "Difficulty", "Duration"]))
    s.append(h3("Learning Information"))
    s.extend(bullets(["Objectives", "Prerequisites", "Skills taught"]))
    s.append(h3("Content"))
    s.extend(bullets(["Ordered lessons", "Lesson materials and examples"]))
    s.append(h2("18.4 Course Lifecycle"))
    s.extend(bullets([
        "Draft",
        "Pending approval",
        "Published",
        "Rejected (with reason for improvement)",
    ]))
    s.append(h2("18.5 Instructor Messaging"))
    s.append(P("Instructors use an inbox to reply to learner questions and receive unread notifications."))
    s.append(h2("18.6 Technical Notes"))
    s.extend(bullets([
        "Instructor APIs support course create/update/submit and stats.",
        "Course editor pages in frontend handle structured authoring.",
        "Published visibility depends on admin approval workflow.",
    ]))
    s.append(fig("p42_img1.png", "Figure 18.1 Instructor System", 185))

    # 19
    s.append(h1("19. MODULE 10 - ADMIN SYSTEM"))
    s.append(h2("19.1 Purpose"))
    s.append(P("Admins maintain the structure that makes personalization possible and keep content quality high."))
    s.append(h2("19.2 Admin Areas in Detail"))
    s.append(tbl(
        ["Area", "Admin responsibilities"],
        [
            ["Users", "Review accounts; enable/disable when needed"],
            ["Skills", "Create and maintain shared skill definitions"],
            ["Careers", "Define careers and required skill levels/importance"],
            ["Discovery questions", "Maintain Find My Career question bank"],
            ["Assessment questions", "Maintain skills-check question bank"],
            ["Courses", "Approve/reject/edit course and lesson content"],
            ["Reviews", "Remove inappropriate feedback"],
            ["Skill Exchange", "Moderate projects"],
            ["Stats", "Monitor overall platform activity"],
        ],
        [CONTENT_W * 0.38, CONTENT_W * 0.62]))
    s.append(h2("19.3 Why Admin Setup Determines Roadmap Quality"))
    s.append(P("If careers, skills, or questions are incomplete:"))
    s.extend(bullets([
        "Discovery becomes inaccurate.",
        "Skills checks become weak.",
        "Roadmaps cannot recommend correct courses.",
    ]))
    s.append(Spacer(1, 8))
    s.append(P("Therefore admin configuration is foundational, not optional."))
    s.append(h2("19.4 Technical Notes"))
    s.extend(bullets([
        "Admin controllers provide secured management APIs.",
        "Frontend admin panel pages map to each management area.",
        "Only Admin role should access these controls.",
    ]))
    s.append(fig("p44_img1.png", "Figure 19.1 Admin System", 185))

    # 20
    s.append(h1("20. ENTITY RELATIONSHIP (ER) DESIGN"))
    s.append(h2("20.1 Purpose of This Section"))
    s.append(P(
        "This section presents the Entity Relationship (ER) design of SkillHub. The diagram is based "
        "on the implemented PostgreSQL / JPA data model and shows how career goals, skills, courses, "
        "and learner progress are stored and connected."))
    s.append(h2("20.2 ER Diagram"))
    s.append(fig(
        "p45_img1.png",
        "Figure 20.1 SkillHub core ER diagram using Crow's Foot notation. A crow's foot means many; a single bar means one.",
        300))
    s.append(h2("20.3 Main Entities"))
    s.extend(bullets([
        "USER stores each account: name, email, role (Learner, Instructor, or Admin), login provider, and enabled status.",
        "CAREER stores a learning target such as Frontend Developer or Data Analyst, including category and whether it is active.",
        "SKILL stores a reusable skill such as Java, SQL, or Docker, used by careers, courses, and the skills check.",
        "CAREER_SKILL links a career to a required skill and records the required level (0-5) and importance.",
        "USER_SKILL stores the learner's current level for a skill and the source of that level (assessment, course, or self-report).",
        "ASSESSMENT_QUESTION stores skills-check items. ASSESSMENT_ATTEMPT stores one completed attempt for a user and career, including the score.",
        "COURSE stores catalog content (title, difficulty, status, instructor). LESSON stores ordered lesson content inside a course.",
        "COURSE_SKILL records which skills a course teaches and the target level it helps the learner reach.",
        "ENROLLMENT records that a user joined a course, with progress percentage and completion time.",
        "LESSON_PROGRESS records that a user finished a specific lesson.",
        "ROADMAP_ITEM is one recommended course in a learner's personal plan, tied to the user, career, and course, with status and order.",
        "CERTIFICATE and BADGE store recognition issued after a user completes a course.",
    ]))
    s.append(h2("20.4 Main Relationships"))
    s.extend(bullets([
        "One USER can have many enrollments, skill rows, assessment attempts, roadmap items, certificates, badges, and lesson-progress rows.",
        "One CAREER requires many SKILLS through CAREER_SKILL. One SKILL can belong to many careers.",
        "One COURSE teaches many SKILLS through COURSE_SKILL and contains many LESSONS.",
        "A USER takes an ASSESSMENT_ATTEMPT for a CAREER. Questions belong to a SKILL, so the attempt can update USER_SKILL levels.",
        "Skill gaps are the difference between CAREER_SKILL.required_level and USER_SKILL.current_level.",
        "ROADMAP_ITEM connects USER, CAREER, and COURSE. Completing an ENROLLMENT can issue a CERTIFICATE and BADGE and unlock the next roadmap item.",
    ]))
    s.append(h2("20.5 Related Support Tables"))
    s.append(P("The core diagram above is the learning path. SkillHub also stores support and community data that were kept off the figure so it stays readable:"))
    s.extend(bullets([
        "CAREER_DISCOVERY_QUESTION stores quiz items whose options weight careers for undecided learners.",
        "COURSE_REVIEW stores learner ratings and comments. COURSE_PREREQUISITE links a course to another required course.",
        "CHAT_MESSAGE stores instructor-learner messages (sender, receiver, optional course, content, sent time).",
        "PROJECT, PROJECT_MEMBER, PROJECT_JOIN_REQUEST, and PROJECT_COMMENT support Skill Exchange collaboration.",
    ]))

    # 21
    s.append(h1("21. SYSTEM FLOWCHART"))
    s.append(h2("21.1 Purpose of This Section"))
    s.append(P(
        "This section shows the main SkillHub processes as standard flowcharts. Each chart has a "
        "clear start and end. Ovals are start or end, rectangles are actions, and diamonds are decisions."))
    s.append(h3("Flow Chart 1: Overall Learner Journey"))
    s.append(fig("p48_img1.png", "Figure 21.1 Overall Learner Journey", 270))
    s.append(P(
        "A learner signs in, opens the Career hub, and either selects a known career or uses discovery "
        "questions to get matches. After a career is chosen, the skills check builds a skill profile, "
        "gaps are found, and a personal roadmap is generated. The learner then enrolls, studies "
        "lessons, earns a certificate or badge, and the next roadmap course unlocks. Side paths such "
        "as browsing the full catalog, messaging, or Skill Exchange can happen at any time and are "
        "not shown here."))
    s.append(h3("Flowchart 2: Career Choice Process"))
    s.append(fig("p50_img1.png", "Figure 21.2 Career Choice Process", 230))
    s.append(P(
        "The Career hub offers two routes. Learners who already know their goal browse the catalog, "
        "read the career detail (responsibilities and required skills), and select it. Learners who are "
        "undecided answer discovery questions. Each option carries career weights, the system ranks "
        "matches, and the learner picks one suggested career. In both cases the selected career "
        "becomes the target for the skills check."))
    s.append(h3("Flowchart 3: Skills Check and Roadmap Generation"))
    s.append(fig("p52_img1.png", "Figure 21.3 Skills Check and Roadmap Generation", 240))
    s.append(P(
        "The system loads the skills required by the selected career and presents assessment questions "
        "for those skills. Answers are stored as USER_SKILL levels. Each level is compared with "
        "CAREER_SKILL.required_level. Where a gap exists, published courses that teach the missing "
        "skill are selected through COURSE_SKILL, ordered, and saved as ROADMAP_ITEM rows. The "
        "learner then sees a personal sequence instead of a random course list."))
    s.append(h3("Flowchart 4: Course Learning and Certificate Issuance"))
    s.append(fig("p54_img1.png", "Figure 21.4 Course Learning and Certificate Issuance", 245))
    s.append(P(
        "The learner enrolls in the recommended course and works through lessons. Each finished "
        "lesson is stored in LESSON_PROGRESS and the enrollment percentage is updated. If lessons "
        "remain, the learner returns to the next lesson. When every lesson is complete, the enrollment "
        "is marked completed, a certificate and badge are issued, the current roadmap item becomes "
        "COMPLETED, and the next course becomes available."))

    # 22
    s.append(h1("22. HOW ALL MODULES CONNECT"))
    s.append(h2("22.1 Dependency Chain"))
    s.append(P("Skills"))
    s.extend(bullets([
        "to Careers (required skills)",
        "to Skills Check (current levels)",
        "to Skill Gaps",
        "to Courses that teach those skills",
        "to Personal Roadmap",
        "to Lessons + Support",
        "to Certificates / Badges",
        "to Skill Exchange practice",
    ]))
    s.append(h2("22.2 Failure Impact Table"))
    s.append(tbl(
        ["Missing piece", "User impact"],
        [
            ["No careers", "No target goal"],
            ["No career skills", "No assessment target"],
            ["No assessment questions", "Weak skill profile"],
            ["No matching courses", "Weak roadmap recommendations"],
            ["No approvals", "Instructor content not visible"],
            ["No support tools", "Higher dropout risk"],
            ["No certificates", "Weak sense of completion"],
        ]))
    s.append(h2("22.3 Healthy Platform Checklist"))
    s.extend(bullets([
        "Clear careers and skill requirements",
        "Discovery questions that separate similar careers",
        "Assessment coverage for important skills",
        "Courses mapped to those skills",
        "Active instructor support",
        "Timely admin approvals",
        "Learners completing and reviewing courses",
    ]))

    # 23
    s.append(h1("23. DETAILED USE CASE SCENARIOS"))
    s.append(h2("23.1 Use Case A - Undecided Beginner (Maya)"))
    s.extend(bullets([
        "Registers as learner and signs in.",
        "Opens Career to Find My Career.",
        "Answers interest questions.",
        "Receives Frontend Developer as a top suggestion.",
        "Confirms career and takes skills check.",
        "Gets roadmap focused on weaker frontend skills.",
        "Enrolls, uses AI helper, messages instructor once.",
        "Completes course, reviews it, earns certificate.",
        "Next roadmap course unlocks.",
        "Joins a Skill Exchange practice project.",
    ]))
    s.append(h2("23.2 Use Case B - Decided Learner (Arun)"))
    s.extend(bullets([
        "Chooses I Know My Career to Backend Developer.",
        "Skills check shows strong databases, weaker containers.",
        "Roadmap prioritizes missing skills instead of repeating strengths.",
        "Learns efficiently because the plan is personalized.",
    ]))
    s.append(h2("23.3 Use Case C - Instructor (Lina)"))
    s.extend(bullets([
        "Creates a course with lessons and skill mapping.",
        "Submits for approval.",
        "Admin publishes it.",
        "Learners begin receiving it in relevant roadmaps/catalog.",
        "Lina answers questions and improves content from reviews.",
    ]))
    s.append(h2("23.4 Use Case D - Admin (Sam)"))
    s.extend(bullets([
        "Improves discovery questions for similar careers.",
        "Checks assessment and course coverage for key skills.",
        "Approves new instructor courses.",
        "Platform recommendations become more accurate.",
    ]))

    # 24
    s.append(h1("24. FEATURES SUMMARY BY ROLE"))
    s.append(h2("24.1 Learner Features"))
    s.extend(bullets([
        "Registration and login",
        "Dashboard and profile",
        "Find My Career / I Know My Career",
        "Career details",
        "Skills check and skill profile",
        "Personal roadmap",
        "Course catalog, enrollment, lessons",
        "Course completion, ratings, reviews",
        "My Learning",
        "AI study helper",
        "Instructor messaging + notifications",
        "Certificates and badges",
        "Skill Exchange participation",
    ]))
    s.append(h2("24.2 Instructor Features"))
    s.extend(bullets([
        "Instructor dashboard and statistics",
        "Course/lesson authoring",
        "Submit for approval",
        "Learner messaging inbox",
    ]))
    s.append(h2("24.3 Admin Features"))
    s.extend(bullets([
        "User management",
        "Skills and careers management",
        "Discovery and assessment question management",
        "Course approval workflow",
        "Review and Skill Exchange moderation",
        "Platform statistics",
    ]))

    # 25
    s.append(h1("25. EXPECTED BENEFITS"))
    s.append(h2("25.1 Benefits for Learners"))
    s.extend(bullets([
        "Clear career direction",
        "Better understanding of current skills",
        "Personal learning plan",
        "Less wasted effort on unrelated courses",
        "Support when stuck",
        "Visible progress and certificates",
        "Peer practice opportunities",
    ]))
    s.append(h2("25.2 Benefits for Instructors"))
    s.extend(bullets([
        "Structured course publishing process",
        "Direct communication with learners",
        "Feedback through ratings and reviews",
    ]))
    s.append(h2("25.3 Benefits for Admins"))
    s.extend(bullets([
        "Central control of careers and skills",
        "Quality control through approvals",
        "Safer community through moderation",
    ]))
    s.append(h2("25.4 Technical / Academic Benefits"))
    s.extend(bullets([
        "Demonstrates full-stack engineering",
        "Shows role-based system design",
        "Shows integration of assessment logic and recommendation flow",
        "Shows practical use of modern web frameworks and database design",
    ]))

    # 26
    s.append(h1("26. TESTING AND VALIDATION APPROACH"))
    s.append(h2("26.1 Functional Validation Examples"))
    s.append(tbl(
        ["Flow", "What to verify"],
        [
            ["Register/Login", "Correct role landing page"],
            ["Find My Career", "Suggestions appear after questions"],
            ["Skills check", "Skill profile is saved"],
            ["Roadmap generation", "Courses match gaps"],
            ["Enrollment/Lessons", "Progress increases"],
            ["Complete course", "Certificate appears"],
            ["Messaging", "Unread notifications update"],
            ["Instructor submit", "Course becomes pending"],
            ["Admin approve", "Course becomes visible"],
        ]))
    s.append(h2("26.2 Role Validation"))
    s.extend(bullets([
        "Learner cannot access admin controls.",
        "Instructor can manage own course authoring features.",
        "Admin can access management panels.",
    ]))
    s.append(h2("26.3 Content Validation"))
    s.extend(bullets([
        "Every important career skill should have assessment coverage.",
        "Important skills should have at least one related course.",
        "Roadmap should not remain empty for standard demo careers.",
    ]))

    # 27
    s.append(h1("27. LIMITATIONS AND FUTURE IMPROVEMENTS"))
    s.append(h2("27.1 Current Limitations"))
    s.extend(bullets([
        "Some advanced quiz/assignment experiences may still be lighter than full enterprise LMS features.",
        "Recommendation quality depends on good admin content setup.",
        "AI answers depend on external API availability and key configuration.",
        "Real-time chat is polling-based rather than fully push-based in the current implementation style.",
    ]))
    s.append(h2("27.2 Future Improvements"))
    s.extend(bullets([
        "Richer per-lesson quizzes and graded assignments",
        "Stronger analytics dashboards for learners and instructors",
        "Improved career comparison tools",
        "Smarter long-term recommendations based on learning history",
        "Enhanced Skill Exchange matching",
        "Mobile application versions",
        "Broader career library and multilingual support",
        "Stronger notification center and email alerts",
    ]))

    # 28
    s.append(h1("28. CONCLUSION"))
    s.append(P(
        "SkillHub is a full-stack career-guided learning platform designed to solve a real problem: "
        "learners know they want growth, but they often do not know what to learn next."))
    s.append(P("The system combines:"))
    s.extend(bullets([
        "Career guidance",
        "Skills assessment",
        "Personalized roadmaps",
        "Courses and lessons",
        "AI and instructor support",
        "Certificates and badges",
        "Peer collaboration",
        "Instructor authoring",
        "Admin quality control",
    ]))
    s.append(Spacer(1, 8))
    s.append(P(
        "Technically, SkillHub is built with React (Vite) on the frontend, Spring Boot (Java) on the "
        "backend, PostgreSQL as the database, JWT/Spring Security for access control, and Google "
        "Gemini for AI learning support."))
    s.append(P("Organizationally, three roles cooperate:"))
    s.extend(bullets([
        "Admins define structure and quality gates.",
        "Instructors create and support learning content.",
        "Learners follow a personal path from career goal to measurable progress.",
    ]))
    s.append(Spacer(1, 8))
    s.append(P(
        "The heart of the system remains: Choose a career to check skills to find gaps to follow "
        "roadmap to learn courses to get help to finish and earn recognition to unlock the next step."))
    s.append(P(
        "This makes SkillHub not only a course website, but a complete guided learning system "
        "suitable as a substantial academic/project demonstration."))

    # 29
    s.append(h1("29. REFERENCES / TOOLS SUMMARY"))
    s.append(h2("29.1 Major Technologies"))
    s.extend(bullets([
        "React.js",
        "Vite",
        "React Router DOM",
        "Axios",
        "Spring Boot",
        "Spring Security",
        "Spring Data JPA",
        "JWT (JJWT)",
        "Spring OAuth2 Client",
        "PostgreSQL",
        "Maven",
        "Java 21",
        "Google Gemini API",
        "Node.js / npm",
        "Git / GitHub",
    ]))
    return s


def build_pdf(path, toc_data=None):
    global toc_entries, STYLES
    toc_entries = []
    STYLES = make_styles()
    doc = SimpleDocTemplate(
        str(path),
        pagesize=letter,
        leftMargin=LEFT,
        rightMargin=RIGHT,
        topMargin=TOP,
        bottomMargin=BOTTOM,
        title="SkillHub_Project_Report",
        author="Group 1 (Gp1)",
    )
    story = build_story(toc_data=toc_data)
    doc.build(story, onFirstPage=page_number, onLaterPages=page_number)
    return toc_entries[:]


def main():
    tmp = Path(r"c:\Users\User\Downloads\myProject\_toc_pass.pdf")
    entries = build_pdf(tmp, toc_data=None)
    entries2 = build_pdf(OUT1, toc_data=entries)
    if entries2 != entries:
        build_pdf(OUT1, toc_data=entries2)
    shutil.copyfile(OUT1, OUT2)
    import pymupdf
    d = pymupdf.open(str(OUT1))
    print("PAGES", d.page_count)
    print("OUT", OUT1)


if __name__ == "__main__":
    main()
