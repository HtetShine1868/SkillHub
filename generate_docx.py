# -*- coding: utf-8 -*-
"""Build an editable Word (.docx) copy of the condensed SkillHub report."""
from pathlib import Path
import shutil

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn, nsmap
from docx.shared import Inches, Pt, RGBColor, Emu, Twips
from docx.enum.style import WD_STYLE_TYPE

FIGS = Path(r"c:\Users\User\Downloads\myProject\report_figures")
OUT1 = Path(r"c:\Users\User\Downloads\SkillHub_Project_Report_Gp1_40pages.docx")
OUT2 = Path(r"c:\Users\User\Downloads\myProject\SkillHub_Project_Report_Gp1_40pages.docx")

GRAY = "D9D9D9"
BLACK = RGBColor(0, 0, 0)


def set_run_font(run, name="Times New Roman", size=12, bold=False, italic=False):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = BLACK


def shade_cell(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_cell_border(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "8")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_paragraph_spacing(p, before=0, after=6, line=240):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line / 240.0  # 240 twips = single; 1.15-ish via 276


def add_page_number(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    set_run_font(run, size=10)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)


def configure_styles(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.font.color.rgb = BLACK
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = normal.paragraph_format
    pf.space_after = Pt(6)
    pf.line_spacing = 1.15
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT

    for name, size, before, after in (
        ("Heading 1", 14, 12, 10),
        ("Heading 2", 13, 10, 6),
        ("Heading 3", 12, 8, 4),
    ):
        st = styles[name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = BLACK
        st.font.italic = False
        st._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.line_spacing = 1.15
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT


class Report:
    def __init__(self):
        self.doc = Document()
        sec = self.doc.sections[0]
        sec.page_width = Inches(8.5)
        sec.page_height = Inches(11)
        sec.left_margin = Inches(1)
        sec.right_margin = Inches(1)
        sec.top_margin = Inches(1)
        sec.bottom_margin = Inches(0.75)
        configure_styles(self.doc)
        add_page_number(sec)
        self.fig_count = 0

    def h1(self, text):
        p = self.doc.add_paragraph(text, style="Heading 1")
        for r in p.runs:
            set_run_font(r, size=14, bold=True)
        return p

    def h2(self, text):
        p = self.doc.add_paragraph(text, style="Heading 2")
        for r in p.runs:
            set_run_font(r, size=13, bold=True)
        return p

    def h3(self, text):
        p = self.doc.add_paragraph(text, style="Heading 3")
        for r in p.runs:
            set_run_font(r, size=12, bold=True)
        return p

    def p(self, text):
        para = self.doc.add_paragraph()
        run = para.add_run(text)
        set_run_font(run, size=12)
        para.paragraph_format.space_after = Pt(6)
        para.paragraph_format.line_spacing = 1.15
        return para

    def ul(self, items):
        for it in items:
            para = self.doc.add_paragraph(it, style="List Bullet")
            for run in para.runs:
                set_run_font(run, size=12)
            para.paragraph_format.space_after = Pt(0)
            para.paragraph_format.space_before = Pt(0)
            para.paragraph_format.line_spacing = 1.15
            para.paragraph_format.left_indent = Inches(0.25)

    def caption(self, text):
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(text)
        set_run_font(run, size=12, italic=True)
        para.paragraph_format.space_before = Pt(4)
        para.paragraph_format.space_after = Pt(10)

    def fig(self, name, caption, width=6.4):
        path = FIGS / name
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run()
        run.add_picture(str(path), width=Inches(width))
        self.fig_count += 1
        self.caption(caption)

    def table(self, headers, rows):
        t = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.LEFT
        t.autofit = True
        for i, h in enumerate(headers):
            cell = t.rows[0].cells[i]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(h)
            set_run_font(run, size=12, bold=True)
            shade_cell(cell, GRAY)
            set_cell_border(cell)
        for r_i, row in enumerate(rows, start=1):
            for c_i, val in enumerate(row):
                cell = t.rows[r_i].cells[c_i]
                cell.text = ""
                p = cell.paragraphs[0]
                run = p.add_run(str(val))
                set_run_font(run, size=12)
                set_cell_border(cell)
        self.doc.add_paragraph()

    def toc_title(self):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(24)
        p.paragraph_format.space_after = Pt(18)
        run = p.add_run("TABLE OF CONTENTS")
        set_run_font(run, size=14, bold=True)

    def toc_items(self, items):
        # Static chapter list (page numbers change in Docs; headings enable Insert > TOC)
        for item in items:
            p = self.doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            run = p.add_run(item)
            set_run_font(run, size=12)

    def page_break(self):
        self.doc.add_page_break()


def build():
    r = Report()

    r.toc_title()
    r.toc_items([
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
    ])
    r.page_break()

    # 1
    r.h1("1. INTRODUCTION")
    r.h2("1.1 Project Background")
    r.p("In today's digital world, many students and career changers want to enter technology fields such as software development, data science, cloud computing, and related areas. Online learning platforms provide many courses, but learners still struggle with important questions:")
    r.ul([
        "Which career should I choose?",
        "What skills do I already have?",
        "What should I learn next?",
        "How can I follow a clear plan instead of random courses?",
        "How can I get help when I am stuck?",
        "How can I prove what I completed?",
    ])
    r.p("SkillHub was developed to solve these problems by combining career guidance, skill assessment, personalized learning roadmaps, course learning, support tools, certificates, and peer collaboration in one system.")
    r.h2("1.2 What is SkillHub?")
    r.p("SkillHub is a career-guided personalized learning platform. It is a full-stack web system with:")
    r.ul([
        "A frontend (user interface) for learners, instructors, and admins",
        "A backend (server application) that processes business logic and security",
        "A database that stores users, careers, skills, courses, progress, certificates, and related data",
    ])
    r.p("SkillHub does more than list courses. It connects:")
    r.ul([
        "Career goals",
        "Required skills",
        "Learner skill levels",
        "Personal roadmaps",
        "Courses and lessons",
        "Help tools (AI assistant and instructor chat)",
        "Certificates and badges",
        "Peer practice through Skill Exchange",
    ])
    r.h2("1.3 Guiding Idea of the System")
    r.p("The system is designed around one clear idea:")
    r.p("Careers need skills. Learning builds skills. Progress unlocks the next step.")
    r.p("This means every major feature supports a continuous growth cycle rather than disconnected course browsing.")
    r.h2("1.4 Importance of the Project")
    r.p("This project is important because it shows how a practical learning platform can:")
    r.ul([
        "Guide undecided learners toward suitable careers.",
        "Measure current ability before recommending content.",
        "Build personal learning plans based on skill gaps.",
        "Support instructors in creating and managing courses.",
        "Allow admins to control quality and platform structure.",
        "Combine learning, messaging, AI support, and recognition in one product.",
    ])

    # 2
    r.h1("2. PROBLEM STATEMENT")
    r.h2("2.1 Existing Problems in Online Learning")
    r.p("Traditional online learning platforms often have these weaknesses:")
    r.p("1. No clear career starting point. Learners browse courses randomly without knowing which career they are aiming for.")
    r.p("2. No reliable skill measurement. Learners do not know their real skill level for a target career.")
    r.p("3. No personal gap analysis. Learners do not clearly see which skills are missing.")
    r.p("4. Generic learning paths. Most platforms recommend the same path to everyone, even when skill levels differ.")
    r.p("5. Weak support while studying. When learners get stuck, they often have little immediate help.")
    r.p("6. Weak proof of completion. Progress may not produce clear certificates or achievement records.")
    r.p("7. Limited peer practice. Learning is often lonely, with little teamwork or project collaboration.")
    r.p("8. Unclear content quality control. Instructor content may be published without a strong approval process.")
    r.p("9. Difficulty finding the right skill partner. Learners may have skills they can share, but struggle to find suitable people who need those skills.")
    r.h2("2.2 Consequences of These Problems")
    r.p("Because of the problems above, learners may:")
    r.ul([
        "Waste time on unrelated courses",
        "Skip important foundations",
        "Feel confused and demotivated",
        "Fail to finish learning paths",
        "Have no clear proof of achievement",
        "Miss opportunities to share skills with others and learn through practical knowledge exchange",
    ])
    r.h2("2.3 How SkillHub Solves the Problem")
    r.p("SkillHub solves these issues by guiding each learner through a structured journey: Career choice to Skills check to Skill gaps to Personal roadmap to Courses and lessons to Help and support to Completion to Certificates to Next step to Skill exchange and collaboration.")
    r.p("At the same time, instructors create teaching content, and admins maintain careers, skills, questions, and quality control. This creates a complete learning ecosystem rather than a simple course catalog.")

    # 3
    r.h1("3. PROJECT OBJECTIVES")
    r.h2("3.1 General Objective")
    r.p("To design and to develop a full-stack career-guided learning platform that helps users discover or select a career, assess skills, generate a personal roadmap, learn through courses, receive support, earn certificates, and collaborate with peers.")
    r.h2("3.2 Specific Objectives")
    r.ul([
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
    ])
    r.h2("3.3 Learning Outcomes Demonstrated by This Project")
    r.p("This project demonstrates the ability to:")
    r.ul([
        "Analyze a real learning problem and design a solution",
        "Separate system roles and permissions clearly",
        "Design end-to-end user workflows",
        "Implement frontend and backend integration",
        "Store and manage structured application data",
        "Combine multiple modules into one coherent product",
    ])

    # 4
    r.h1("4. SCOPE OF THE PROJECT")
    r.h2("4.1 In Scope")
    r.p("The project includes:")
    r.h3("Functional Scope")
    r.ul([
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
    ])
    r.h3("Technical Scope")
    r.ul([
        "React-based frontend web application",
        "Spring Boot backend REST API",
        "PostgreSQL database",
        "JWT-based authentication and optional Google login",
        "Role-based route and API protection",
    ])
    r.h2("4.2 Out of Scope")
    r.p("The following are outside the main current scope or only partially covered:")
    r.ul([
        "Native mobile applications (iOS/Android apps)",
        "Fully advanced proctored examination systems",
        "Heavy payment/subscription billing",
        "Very advanced recommendation AI beyond current assessment/roadmap logic",
    ])
    r.h2("4.3 Assumptions")
    r.ul([
        "Users have internet access and a modern web browser.",
        "Admins will maintain careers, skills, and questions.",
        "Instructors will create meaningful course content.",
        "Learners will complete skills checks honestly for better roadmap quality.",
    ])

    # 5
    r.h1("5. TECHNOLOGIES USED")
    r.p("This section explains the main technologies used to build SkillHub and why they were chosen.")
    r.h2("5.1 Technology Stack Overview")
    r.table(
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
        ])
    r.h2("5.2 Frontend Technologies (Detailed)")
    r.p("React is used to create reusable interface components such as navigation bars, dashboards, forms, lesson pages, and chat panels. Vite is the frontend development and build tool. React Router manages page paths and protected pages based on login and role. Axios sends requests to the backend (login, load courses, submit assessment, generate roadmap, send messages). Lucide React provides icons and Framer Motion provides simple animations.")
    r.h2("5.3 Backend Technologies (Detailed)")
    r.p("Spring Boot is the main backend framework. It provides REST APIs for register and login, career matches, skills-check grading, roadmap generation, enrollments and certificates, chat messages, and admin/instructor operations.")
    r.p("Spring Security protects private APIs. After login, the system issues a JWT stored in an HTTP-only cookie. This supports role-based access for Learner, Instructor, and Admin. Spring OAuth2 Client allows optional Google account login. Spring Data JPA and Hibernate map Java objects to database tables. Validation annotations check incoming data; Jackson converts JSON; Lombok reduces repetitive backend code.")
    r.h2("5.4 Database Technology")
    r.p("PostgreSQL is used as the main relational database. It stores:")
    r.ul([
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
    ])
    r.p("In this project setup, PostgreSQL can be hosted through a cloud Postgres provider (for example Supabase-hosted PostgreSQL), while the application uses standard database connection settings.")
    r.h2("5.5 AI Technology")
    r.p("The AI study helper uses Google Gemini to answer learner questions about the current lesson. The backend sends lesson context and the learner's question, then returns a helpful explanation, example, summary, or hint. If the AI key is unavailable, the system can fall back to a basic local response so learning support does not fully break.")
    r.h2("5.6 Development and Project Tools")
    r.table(
        ["Tool", "Use in project"],
        [
            ["Visual Studio Code / Cursor", "Writing and editing code"],
            ["Node.js + npm", "Frontend package installation and scripts"],
            ["Maven Wrapper (mvnw)", "Running and building Spring Boot backend"],
            ["Git / GitHub", "Version control and project sharing"],
            ["Browser DevTools", "Frontend testing and debugging"],
            [".env configuration", "Keep secrets (database password, API keys) out of source code"],
            ["Startup scripts (start-all.ps1 / .bat)", "Start backend and frontend together"],
        ])
    r.h2("5.7 High-Level Technical Flow")
    r.ul([
        "Browser (React Frontend)",
        "HTTPS / API requests (Axios)",
        "Spring Boot Backend (Java)",
        "Security check (JWT / roles)",
        "Business Services (Career, Assessment, Roadmap, Enrollment, Chat, AI, Admin...)",
        "PostgreSQL Database",
    ])

    # 6
    r.h1("6. SYSTEM OVERVIEW")
    r.h2("6.1 System Purpose")
    r.p("SkillHub is designed as a complete learning journey platform. Its purpose is to help a learner move from career confusion to structured skill growth.")
    r.h2("6.2 Main Capabilities")
    r.p("SkillHub provides:")
    r.ul([
        "Career discovery and career selection",
        "Skills assessment and gap detection",
        "Personalized roadmap generation",
        "Course and lesson learning",
        "AI and instructor support",
        "Progress tracking and certificates",
        "Peer collaboration through Skill Exchange",
        "Instructor content creation",
        "Admin quality and structure control",
    ])
    r.h2("6.3 Difference From a Normal Course Website")
    r.table(
        ["Normal course website", "SkillHub"],
        [
            ["Random browsing", "Career goal first"],
            ["Weak personalization", "Roadmap based on skill gaps"],
            ["Same path for everyone", "Different path per learner"],
            ["Limited support", "AI helper + instructor chat"],
            ["Weak completion proof", "Certificates and badges"],
            ["Little peer practice", "Skill Exchange projects"],
        ])
    r.h2("6.4 Questions Answered by SkillHub")
    r.table(
        ["Question", "System answer"],
        [
            ["What career am I aiming for?", "Career discovery or career browsing"],
            ["What can I already do?", "Skills check and skill profile"],
            ["What should I learn next?", "Personal roadmap and course recommendations"],
            ["How do I prove I finished?", "Certificates, badges, and progress records"],
        ])

    # 7
    r.h1("7. SYSTEM ARCHITECTURE")
    r.h2("7.1 Architecture Style")
    r.p("SkillHub uses a three-tier style architecture:")
    r.ul([
        "Presentation Layer (Frontend) - what users see and click",
        "Application Layer (Backend) - business rules, security, APIs",
        "Data Layer (Database) - permanent storage",
    ])
    r.h2("7.2 Frontend Structure")
    r.p("The frontend is organized by pages and shared components, including:")
    r.ul([
        "Public pages (landing, login, register)",
        "Learner pages (dashboard, career, assessment, roadmap, courses, lessons, certificates, chat, skill exchange)",
        "Instructor pages (dashboard, course editor, messages)",
        "Admin pages (users, careers, skills, questions, courses, reviews, projects, stats)",
        "Shared contexts for authentication and chat notifications",
    ])
    r.h2("7.3 Backend Structure")
    r.p("The backend is organized by feature domains, such as:")
    r.ul([
        "Auth and security", "Career and discovery", "Assessment", "Roadmap",
        "Courses and lessons", "Enrollment and certificates", "Chat", "AI tutor",
        "Skill Exchange", "Instructor services", "Admin services",
        "Data initializer for starter content",
    ])
    r.h2("7.4 Security Architecture")
    r.p("1. User login with email/password or Google.")
    r.p("2. Backend verifies identity and creates a secure session token (JWT).")
    r.p("3. Token is stored in a protected browser cookie.")
    r.p("4. Later requests are checked for valid login.")
    r.p("5. Role checks decide whether the user can access learner, instructor, or admin features.")
    r.h2("7.5 Deployment / Run Model")
    r.p("For local project use:")
    r.ul([
        "Backend runs as a Spring Boot application (commonly on port 8080).",
        "Frontend runs as a Vite React app (commonly on port 5173).",
        "Both can be started using project startup scripts after environment values are loaded.",
    ])

    # 8
    r.h1("8. USER ROLES AND RESPONSIBILITIES")
    r.h2("8.1 Learner (Student)")
    r.p("Learners are the primary users.")
    r.h3("Goals")
    r.ul(["Find or confirm a career", "Learn missing skills", "Complete courses", "Earn recognition", "Practice with peers"])
    r.h3("Key Actions")
    r.ul([
        "Register / sign in", "Use Career hub", "Take skills check", "Follow roadmap",
        "Enroll and study courses", "Use AI helper and messaging", "Track My Learning",
        "View certificates", "Join Skill Exchange",
    ])
    r.h3("Main Menu Areas")
    r.p("Dashboard, Career, Courses, My Learning, Messages, Skill Exchange, Certificates, Profile")
    r.h2("8.2 Instructor")
    r.p("Instructors create teaching content and support learners.")
    r.h3("Goals")
    r.ul(["Publish useful courses", "Help learners who ask questions", "Improve content using feedback"])
    r.h3("Key Actions")
    r.ul(["Create and edit courses/lessons", "Submit courses for approval", "Reply to learner messages", "Monitor course stats"])
    r.p("Boundaries: Instructors do not fully control careers, global skills, or platform-wide user management.")
    r.h2("8.3 Admin")
    r.p("Admins maintain structure and quality.")
    r.h3("Goals")
    r.ul(["Keep careers and skills accurate", "Keep questions useful", "Approve quality courses", "Keep community content safe"])
    r.h3("Key Actions")
    r.ul([
        "Manage users", "Manage skills and careers", "Manage discovery and assessment questions",
        "Approve/reject courses", "Moderate reviews and Skill Exchange projects", "View platform stats",
    ])
    r.h2("8.4 Role Collaboration Model")
    r.ul([
        "Admin builds the structure (careers, skills, questions, approvals)",
        "Instructor fills the structure (courses and lessons)",
        "Learner walks the path (career to skills check to roadmap to learning to certificates)",
    ])

    # 9
    r.h1("9. MAIN SYSTEM WORKFLOW")
    r.h2("9.1 End-to-End Learner Flow")
    r.ul([
        "Create account / Sign in", "Open Dashboard", "Open Career",
        "Find my career or I already know my career", "Get suggestions / Browse and select",
        "Take skills check", "Create skill profile", "Identify skill gaps",
        "Generate personal roadmap", "Enroll in recommended courses",
        "Study lessons (AI helper / instructor chat)", "Complete course", "Rate and review",
        "Earn certificate / badge", "Roadmap updates", "Next course unlocks",
    ])
    r.h2("9.2 Side Paths Available Anytime")
    r.ul([
        "Browse full course catalog", "Change career later", "Open Messages",
        "Join Skill Exchange", "Check Certificates / Profile",
        "Continue unfinished courses from My Learning",
    ])
    r.h2("9.3 Why Order Matters")
    r.p("Random course browsing can still teach useful topics, but it often creates:")
    r.ul(["Weak foundations", "Unrelated learning", "Slow career progress"])
    r.p("SkillHub's recommended order is: Goal to Current level to Plan to Learning to Proof to Next step.")

    # 10
    r.h1("10. MODULE 1 - ACCOUNT AND ACCESS")
    r.h2("10.1 Purpose")
    r.p("This module manages identity, login, and role-based entry into the correct part of the system.")
    r.h2("10.2 Registration")
    r.p("During registration, a user generally:")
    r.ul([
        "Chooses role path (Learner or Instructor).", "Enters full name.", "Enters email.",
        "Creates password and confirmation.", "Submits the form.",
    ])
    r.p("After success, the account is created in the database, a role is assigned, and the user can sign in immediately (for normal learner/instructor registration). Optional profile details such as bio or profile picture can be completed later.")
    r.h2("10.3 Sign-In")
    r.p("Sign-in supports email and password, plus optional Google sign-in. After successful authentication:")
    r.table(
        ["Role", "Landing area"],
        [["Learner", "Learner dashboard"], ["Instructor", "Instructor dashboard"], ["Admin", "Admin panel"]])
    r.h2("10.4 Technical Notes for This Module")
    r.ul([
        "Backend auth endpoints handle register, login, current user info, and logout.",
        "JWT cookie supports authenticated requests.",
        "Frontend auth context keeps login state available across pages.",
        "Protected routes prevent unauthorized page access.",
    ])
    r.h2("10.5 Dashboard and Profile")
    r.p("Dashboard shows current journey status and next actions, such as career goal, roadmap progress, current course, and continue-learning shortcuts. Profile shows personal identity and account details, and can display achievements such as certificates and badges.")

    # 11
    r.h1("11. MODULE 2 - CAREER GUIDANCE")
    r.h2("11.1 Purpose")
    r.p("Career guidance sets the target before learning begins. Without a career target, a roadmap has no clear destination.")
    r.h2("11.2 Career Hub Design")
    r.p("The Career area presents two clear options so every learner has a suitable entry path.")
    r.fig("p24_img1.png", "Figure 11.1 Career Guidance")
    r.h3("Option A - Find My Career")
    r.p("For undecided learners. Detailed process:")
    r.ul([
        "Learner answers interest questions.",
        "Each answer supports some careers more than others.",
        "System calculates match scores.",
        "Ranked career suggestions are displayed.",
        "Learner compares options and selects one.",
        "System continues to skills check for that career.",
    ])
    r.p("Question themes may include preferred work type, daily activities, desired impact, and comfort with logic, visual design, statistics, or automation.")
    r.h3("Option B - I Know My Career")
    r.p("For decided learners. Detailed process:")
    r.ul([
        "Browse career list.", "Open career detail page.",
        "Review description, responsibilities, and required skills.",
        "Confirm career.", "Continue to skills check.",
    ])
    r.h2("11.3 Example Careers in the System")
    r.ul([
        "Backend Developer", "Frontend Developer", "Full Stack Engineer", "Data Scientist",
        "DevOps Engineer", "Cloud Architect", "Machine Learning Engineer", "Mobile Developer",
    ])
    r.h2("11.4 Career Detail Information")
    r.p("A career page typically includes career name and category, description of the role, responsibilities, and required skills with importance levels.")
    r.h2("11.5 Technical Notes for This Module")
    r.ul([
        "Careers and career-skill relationships are stored in the database.",
        "Discovery questions contain weighted options linked to careers.",
        "Match calculation ranks careers by accumulated weights and normalized scores.",
        "Admin interfaces allow updating careers and discovery questions.",
    ])
    r.h2("11.6 Changing Career Later")
    r.p("Learners may change career goals later. In that case a new skills check should be taken and a new roadmap can be generated. Previous completed courses remain in history, but recommendations adapt to the new goal.")

    # 12
    r.h1("12. MODULE 3 - SKILLS CHECK AND SKILL PROFILE")
    r.h2("12.1 Purpose")
    r.p("The skills check estimates how ready a learner is for the selected career.")
    r.h2("12.2 Why This Module Is Critical")
    r.p("If SkillHub recommended courses without measuring ability:")
    r.ul(["Advanced learners would waste time on basics.", "Beginners would be overwhelmed by advanced content."])
    r.h2("12.3 Question Types")
    r.table(
        ["Type", "Description", "Example use"],
        [
            ["Self-rating", "Learner selects experience level", "Beginner to Advanced"],
            ["Knowledge / understanding", "Multiple-choice checks", "Verify real understanding"],
        ])
    r.p("Questions are selected according to the skills required by the chosen career.")
    r.h2("12.4 Result Processing (Written Detail)")
    r.p("After submission, the system:")
    r.ul([
        "Groups answers by skill.",
        "Uses self-rating values and knowledge correctness.",
        "Estimates a final level per skill.",
        "Saves or updates the learner's skill profile.",
    ])
    r.p("This profile becomes the learner's current ability map for roadmap generation.")
    r.h2("12.5 Skill Gap Definition")
    r.p("A skill gap exists when: Required career level > Current learner level. Larger and more important gaps usually receive higher priority in planning.")
    r.h2("12.6 Technical Notes for This Module")
    r.ul([
        "Assessment questions are linked to skills in the database.",
        "Backend assessment services grade answers and write user-skill records.",
        "Admins can manage assessment questions through the admin panel.",
        "Seed data includes self-rating and knowledge questions for key skills.",
    ])
    r.fig("p28_img1.png", "Figure 12.1 Skill Check and Skill Profile")

    # 13
    r.h1("13. MODULE 4 - PERSONAL ROADMAP")
    r.h2("13.1 Purpose")
    r.p("The personal roadmap converts skill gaps into an ordered learning plan.")
    r.h2("13.2 Why Roadmaps Differ Between Users")
    r.p("Roadmaps are personal because:")
    r.ul([
        "Different careers require different skills.",
        "Different learners have different starting levels.",
        "Different gaps need different courses and sequences.",
    ])
    r.h2("13.3 Roadmap Generation Steps (Detailed)")
    r.ul([
        "Load selected career requirements.", "Load learner skill profile.", "Compute gaps.",
        "Find courses that teach the missing/weak skills.",
        "Order courses using prerequisites where needed.",
        "Save roadmap items with statuses.", "Display plan to the learner.",
    ])
    r.h2("13.4 Roadmap Item States")
    r.table(
        ["State", "Meaning"],
        [
            ["Locked", "Earlier required step not finished"],
            ["Available", "Ready to begin"],
            ["In progress", "Learner already enrolled and studying"],
            ["Completed", "Finished successfully"],
        ])
    r.h2("13.5 What Learners See")
    r.ul([
        "Career linked to the roadmap", "Overall completion percentage", "Ordered course steps",
        "Recommendation reason (for example, closing a specific skill gap)", "Start / Continue actions",
    ])
    r.h2("13.6 Roadmap Updates Over Time")
    r.p("When a course is completed, the related roadmap item becomes completed, progress percentage increases, the next locked item may unlock, and the learner receives a clear next action.")
    r.h2("13.7 Technical Notes for This Module")
    r.ul([
        "Roadmap service compares user skills and career skills.",
        "Course-skill mappings help select relevant courses.",
        "Enrollment progress syncs with roadmap item status.",
    ])
    r.fig("p30_img1.png", "Figure 13.1 Personal RoadMap")

    # 14
    r.h1("14. MODULE 5 - COURSES AND LESSONS")
    r.h2("14.1 Purpose")
    r.p("Courses and lessons deliver the actual learning content that closes skill gaps.")
    r.h2("14.2 Course Discovery")
    r.p("Learners can find courses from:")
    r.ul(["Personal roadmap recommendations", "Full course catalog", "Dashboard continue actions", "My Learning page"])
    r.p("Course cards typically show title, category, difficulty, duration, rating, and short description.")
    r.h2("14.3 Course Page Details")
    r.p("A course page generally includes full description, difficulty and estimated duration, skills related to the course, lesson list, reviews and ratings, and an Enroll / Continue button.")
    r.h2("14.4 Lesson Learning Experience")
    r.p("After enrollment, learners open lessons that may include explanations, examples, practical demonstrations, and estimated study time. Learners can move sequentially or jump via lesson navigation, then continue later from saved progress.")
    r.h2("14.5 Enrollment and Completion Logic")
    r.p("Important actions include:")
    r.ul([
        "Enroll in a course", "Mark lessons complete", "Complete the full course",
        "Optionally submit a course assessment", "Write a rating/review",
    ])
    r.p("A dedicated complete-course action is important because learners may skip around lessons. Completing the whole course ensures progress and certificate issuance remain reliable.")
    r.h2("14.6 My Learning")
    r.p("My Learning acts as a personal library of in-progress courses, completed courses, and quick continue shortcuts.")
    r.h2("14.7 Technical Notes for This Module")
    r.ul([
        "Course and lesson data are stored relationally.",
        "Enrollment records track progress percentage and completion.",
        "Lesson progress records support fine-grained completion tracking.",
        "Review APIs store ratings and written feedback.",
        "Instructor and admin tools manage course lifecycle (draft to pending to published/rejected).",
    ])
    r.fig("p33_img1.png", "Figure 14.1 Courses and Lessons")

    # 15
    r.h1("15. MODULE 6 - LEARNING SUPPORT (AI HELPER AND MESSAGING)")
    r.h2("15.1 Purpose")
    r.p("Support tools reduce frustration and help learners continue when they get stuck.")
    r.h2("15.2 AI Study Helper (Detailed)")
    r.p("During lesson study, learners can ask the AI helper for:")
    r.ul([
        "Simpler explanation", "Examples", "Lesson summary",
        "Clarification of a difficult part", "Practice questions", "Hints without full answers",
    ])
    r.p("The helper uses the current lesson context so responses stay relevant. Backend AI service communicates with Google Gemini using the lesson title/content and user prompt. Environment configuration stores the API key securely.")
    r.h2("15.3 Instructor Messaging (Detailed)")
    r.p("Learners can message instructors for human support. Typical needs include concept clarification, course-specific advice, and motivation or mentoring questions. Messaging is available from learning pages and from a dedicated Messages area.")
    r.h2("15.4 Notifications")
    r.p("To avoid missed replies, SkillHub provides:")
    r.ul(["Unread counters in navigation", "Toast-style alerts", "Optional notification sound"])
    r.p("Seen state is tracked so notifications clear after conversations are opened. Chat uses REST APIs with frontend polling for near-real-time unread updates.")
    r.h2("15.5 Choosing Support Type")
    r.table(
        ["Need", "Recommended support"],
        [
            ["Quick rephrase or example", "AI helper"],
            ["Summary of current lesson", "AI helper"],
            ["Personal judgment / mentoring", "Instructor message"],
            ["Course-specific human help", "Instructor message"],
        ])
    r.fig("p36_img1.png", "Figure 15.1 Learning Support")

    # 16
    r.h1("16. MODULE 7 - PROGRESS, CERTIFICATES, AND BADGES")
    r.h2("16.1 Purpose")
    r.p("This module makes learning progress visible and provable.")
    r.h2("16.2 Progress Tracking Dimensions")
    r.p("Learners can track:")
    r.ul(["Lesson-level progress", "Course-level progress", "Roadmap-level progress", "Historical completed learning"])
    r.h2("16.3 Certificates")
    r.p("When a learner completes an eligible course, SkillHub can issue a certificate. A certificate represents course enrollment, successful completion, and a system-recorded achievement. Certificates are available in the Certificates area and may also appear in profile-related views.")
    r.h2("16.4 Badges")
    r.p("Badges provide lighter recognition for achievements and milestones. They support motivation in addition to formal certificates.")
    r.h2("16.5 Completion-to-Recognition Flow")
    r.ul([
        "Learner finishes lessons / completes course.", "System records completion.",
        "Certificate and/or badge can be issued.", "Learner may rate and review the course.",
        "Roadmap status updates for next steps.",
    ])
    r.h2("16.6 Technical Notes")
    r.ul([
        "Enrollment completion logic issues certificate/badge records.",
        "A dedicated complete-course endpoint helps avoid missing certificates when lessons were completed out of order.",
        "Frontend waits for completion before loading certificate display to reduce timing issues.",
    ])
    r.fig("p38_img1.png", "Figure 16.1 Progress, Certificates, Badges")

    # 17
    r.h1("17. MODULE 8 - SKILL EXCHANGE")
    r.h2("17.1 Purpose")
    r.p("Skill Exchange adds collaborative practice. Courses teach concepts; projects help learners apply skills with peers.")
    r.h2("17.2 Learner Capabilities")
    r.ul([
        "Browse recruiting projects", "View required skills, level, duration, and team size",
        "Create projects", "Apply to join", "Approve/reject join requests (owners)",
        "Comment and discuss", "Track own projects and requests",
    ])
    r.h2("17.3 Example Project Types")
    r.ul([
        "Team learning website project", "Cloud setup practice group",
        "Data analysis mini-project", "Open learning-tool improvement project",
    ])
    r.h2("17.4 Place in Overall Journey")
    r.p("Recommended pattern: Learn concept in a course to practice in Skill Exchange to return to roadmap for next skill.")
    r.h2("17.5 Technical Notes")
    r.ul([
        "Projects, members, join requests, and comments are stored as related records.",
        "Admin moderation supports approve/flag/delete actions.",
        "Seed data can include sample projects for demonstration.",
    ])
    r.fig("p40_img1.png", "Figure 17.1 Skill Exchange")

    # 18
    r.h1("18. MODULE 9 - INSTRUCTOR SYSTEM")
    r.h2("18.1 Purpose")
    r.p("Enable instructors to create quality learning content and support enrolled/contacting learners.")
    r.h2("18.2 Instructor Dashboard Details")
    r.p("Instructors can monitor:")
    r.ul([
        "Total courses", "Draft / pending / published / rejected counts",
        "Enrollment numbers", "Average ratings", "Recent reviews",
    ])
    r.h2("18.3 Course Authoring Details")
    r.p("Instructors provide:")
    r.h3("Basic Information")
    r.ul(["Title", "Descriptions", "Difficulty", "Duration"])
    r.h3("Learning Information")
    r.ul(["Objectives", "Prerequisites", "Skills taught"])
    r.h3("Content")
    r.ul(["Ordered lessons", "Lesson materials and examples"])
    r.h2("18.4 Course Lifecycle")
    r.ul(["Draft", "Pending approval", "Published", "Rejected (with reason for improvement)"])
    r.h2("18.5 Instructor Messaging")
    r.p("Instructors use an inbox to reply to learner questions and receive unread notifications.")
    r.h2("18.6 Technical Notes")
    r.ul([
        "Instructor APIs support course create/update/submit and stats.",
        "Course editor pages in frontend handle structured authoring.",
        "Published visibility depends on admin approval workflow.",
    ])
    r.fig("p42_img1.png", "Figure 18.1 Instructor System")

    # 19
    r.h1("19. MODULE 10 - ADMIN SYSTEM")
    r.h2("19.1 Purpose")
    r.p("Admins maintain the structure that makes personalization possible and keep content quality high.")
    r.h2("19.2 Admin Areas in Detail")
    r.table(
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
        ])
    r.h2("19.3 Why Admin Setup Determines Roadmap Quality")
    r.p("If careers, skills, or questions are incomplete:")
    r.ul(["Discovery becomes inaccurate.", "Skills checks become weak.", "Roadmaps cannot recommend correct courses."])
    r.p("Therefore admin configuration is foundational, not optional.")
    r.h2("19.4 Technical Notes")
    r.ul([
        "Admin controllers provide secured management APIs.",
        "Frontend admin panel pages map to each management area.",
        "Only Admin role should access these controls.",
    ])
    r.fig("p44_img1.png", "Figure 19.1 Admin System")

    # 20
    r.h1("20. ENTITY RELATIONSHIP (ER) DESIGN")
    r.h2("20.1 Purpose of This Section")
    r.p("This section presents the Entity Relationship (ER) design of SkillHub. The diagram is based on the implemented PostgreSQL / JPA data model and shows how career goals, skills, courses, and learner progress are stored and connected.")
    r.h2("20.2 ER Diagram")
    r.fig(
        "p45_img1.png",
        "Figure 20.1 SkillHub core ER diagram using Crow's Foot notation. A crow's foot means many; a single bar means one.",
        width=6.4)
    r.h2("20.3 Main Entities")
    r.ul([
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
    ])
    r.h2("20.4 Main Relationships")
    r.ul([
        "One USER can have many enrollments, skill rows, assessment attempts, roadmap items, certificates, badges, and lesson-progress rows.",
        "One CAREER requires many SKILLS through CAREER_SKILL. One SKILL can belong to many careers.",
        "One COURSE teaches many SKILLS through COURSE_SKILL and contains many LESSONS.",
        "A USER takes an ASSESSMENT_ATTEMPT for a CAREER. Questions belong to a SKILL, so the attempt can update USER_SKILL levels.",
        "Skill gaps are the difference between CAREER_SKILL.required_level and USER_SKILL.current_level.",
        "ROADMAP_ITEM connects USER, CAREER, and COURSE. Completing an ENROLLMENT can issue a CERTIFICATE and BADGE and unlock the next roadmap item.",
    ])
    r.h2("20.5 Related Support Tables")
    r.p("The core diagram above is the learning path. SkillHub also stores support and community data that were kept off the figure so it stays readable:")
    r.ul([
        "CAREER_DISCOVERY_QUESTION stores quiz items whose options weight careers for undecided learners.",
        "COURSE_REVIEW stores learner ratings and comments. COURSE_PREREQUISITE links a course to another required course.",
        "CHAT_MESSAGE stores instructor-learner messages (sender, receiver, optional course, content, sent time).",
        "PROJECT, PROJECT_MEMBER, PROJECT_JOIN_REQUEST, and PROJECT_COMMENT support Skill Exchange collaboration.",
    ])

    # 21
    r.h1("21. SYSTEM FLOWCHART")
    r.h2("21.1 Purpose of This Section")
    r.p("This section shows the main SkillHub processes as standard flowcharts. Each chart has a clear start and end. Ovals are start or end, rectangles are actions, and diamonds are decisions.")
    r.h3("Flow Chart 1: Overall Learner Journey")
    r.fig("p48_img1.png", "Figure 21.1 Overall Learner Journey", width=4.6)
    r.p("A learner signs in, opens the Career hub, and either selects a known career or uses discovery questions to get matches. After a career is chosen, the skills check builds a skill profile, gaps are found, and a personal roadmap is generated. The learner then enrolls, studies lessons, earns a certificate or badge, and the next roadmap course unlocks. Side paths such as browsing the full catalog, messaging, or Skill Exchange can happen at any time and are not shown here.")
    r.h3("Flowchart 2: Career Choice Process")
    r.fig("p50_img1.png", "Figure 21.2 Career Choice Process", width=4.6)
    r.p("The Career hub offers two routes. Learners who already know their goal browse the catalog, read the career detail (responsibilities and required skills), and select it. Learners who are undecided answer discovery questions. Each option carries career weights, the system ranks matches, and the learner picks one suggested career. In both cases the selected career becomes the target for the skills check.")
    r.h3("Flowchart 3: Skills Check and Roadmap Generation")
    r.fig("p52_img1.png", "Figure 21.3 Skills Check and Roadmap Generation", width=4.6)
    r.p("The system loads the skills required by the selected career and presents assessment questions for those skills. Answers are stored as USER_SKILL levels. Each level is compared with CAREER_SKILL.required_level. Where a gap exists, published courses that teach the missing skill are selected through COURSE_SKILL, ordered, and saved as ROADMAP_ITEM rows. The learner then sees a personal sequence instead of a random course list.")
    r.h3("Flowchart 4: Course Learning and Certificate Issuance")
    r.fig("p54_img1.png", "Figure 21.4 Course Learning and Certificate Issuance", width=4.6)
    r.p("The learner enrolls in the recommended course and works through lessons. Each finished lesson is stored in LESSON_PROGRESS and the enrollment percentage is updated. If lessons remain, the learner returns to the next lesson. When every lesson is complete, the enrollment is marked completed, a certificate and badge are issued, the current roadmap item becomes COMPLETED, and the next course becomes available.")

    # 22
    r.h1("22. HOW ALL MODULES CONNECT")
    r.h2("22.1 Dependency Chain")
    r.p("Skills")
    r.ul([
        "to Careers (required skills)", "to Skills Check (current levels)", "to Skill Gaps",
        "to Courses that teach those skills", "to Personal Roadmap", "to Lessons + Support",
        "to Certificates / Badges", "to Skill Exchange practice",
    ])
    r.h2("22.2 Failure Impact Table")
    r.table(
        ["Missing piece", "User impact"],
        [
            ["No careers", "No target goal"],
            ["No career skills", "No assessment target"],
            ["No assessment questions", "Weak skill profile"],
            ["No matching courses", "Weak roadmap recommendations"],
            ["No approvals", "Instructor content not visible"],
            ["No support tools", "Higher dropout risk"],
            ["No certificates", "Weak sense of completion"],
        ])
    r.h2("22.3 Healthy Platform Checklist")
    r.ul([
        "Clear careers and skill requirements",
        "Discovery questions that separate similar careers",
        "Assessment coverage for important skills",
        "Courses mapped to those skills",
        "Active instructor support",
        "Timely admin approvals",
        "Learners completing and reviewing courses",
    ])

    # 23
    r.h1("23. DETAILED USE CASE SCENARIOS")
    r.h2("23.1 Use Case A - Undecided Beginner (Maya)")
    r.ul([
        "Registers as learner and signs in.", "Opens Career to Find My Career.",
        "Answers interest questions.", "Receives Frontend Developer as a top suggestion.",
        "Confirms career and takes skills check.", "Gets roadmap focused on weaker frontend skills.",
        "Enrolls, uses AI helper, messages instructor once.",
        "Completes course, reviews it, earns certificate.",
        "Next roadmap course unlocks.", "Joins a Skill Exchange practice project.",
    ])
    r.h2("23.2 Use Case B - Decided Learner (Arun)")
    r.ul([
        "Chooses I Know My Career to Backend Developer.",
        "Skills check shows strong databases, weaker containers.",
        "Roadmap prioritizes missing skills instead of repeating strengths.",
        "Learns efficiently because the plan is personalized.",
    ])
    r.h2("23.3 Use Case C - Instructor (Lina)")
    r.ul([
        "Creates a course with lessons and skill mapping.", "Submits for approval.",
        "Admin publishes it.", "Learners begin receiving it in relevant roadmaps/catalog.",
        "Lina answers questions and improves content from reviews.",
    ])
    r.h2("23.4 Use Case D - Admin (Sam)")
    r.ul([
        "Improves discovery questions for similar careers.",
        "Checks assessment and course coverage for key skills.",
        "Approves new instructor courses.",
        "Platform recommendations become more accurate.",
    ])

    # 24
    r.h1("24. FEATURES SUMMARY BY ROLE")
    r.h2("24.1 Learner Features")
    r.ul([
        "Registration and login", "Dashboard and profile", "Find My Career / I Know My Career",
        "Career details", "Skills check and skill profile", "Personal roadmap",
        "Course catalog, enrollment, lessons", "Course completion, ratings, reviews",
        "My Learning", "AI study helper", "Instructor messaging + notifications",
        "Certificates and badges", "Skill Exchange participation",
    ])
    r.h2("24.2 Instructor Features")
    r.ul(["Instructor dashboard and statistics", "Course/lesson authoring", "Submit for approval", "Learner messaging inbox"])
    r.h2("24.3 Admin Features")
    r.ul([
        "User management", "Skills and careers management",
        "Discovery and assessment question management", "Course approval workflow",
        "Review and Skill Exchange moderation", "Platform statistics",
    ])

    # 25
    r.h1("25. EXPECTED BENEFITS")
    r.h2("25.1 Benefits for Learners")
    r.ul([
        "Clear career direction", "Better understanding of current skills", "Personal learning plan",
        "Less wasted effort on unrelated courses", "Support when stuck",
        "Visible progress and certificates", "Peer practice opportunities",
    ])
    r.h2("25.2 Benefits for Instructors")
    r.ul(["Structured course publishing process", "Direct communication with learners", "Feedback through ratings and reviews"])
    r.h2("25.3 Benefits for Admins")
    r.ul(["Central control of careers and skills", "Quality control through approvals", "Safer community through moderation"])
    r.h2("25.4 Technical / Academic Benefits")
    r.ul([
        "Demonstrates full-stack engineering", "Shows role-based system design",
        "Shows integration of assessment logic and recommendation flow",
        "Shows practical use of modern web frameworks and database design",
    ])

    # 26
    r.h1("26. TESTING AND VALIDATION APPROACH")
    r.h2("26.1 Functional Validation Examples")
    r.table(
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
        ])
    r.h2("26.2 Role Validation")
    r.ul([
        "Learner cannot access admin controls.",
        "Instructor can manage own course authoring features.",
        "Admin can access management panels.",
    ])
    r.h2("26.3 Content Validation")
    r.ul([
        "Every important career skill should have assessment coverage.",
        "Important skills should have at least one related course.",
        "Roadmap should not remain empty for standard demo careers.",
    ])

    # 27
    r.h1("27. LIMITATIONS AND FUTURE IMPROVEMENTS")
    r.h2("27.1 Current Limitations")
    r.ul([
        "Some advanced quiz/assignment experiences may still be lighter than full enterprise LMS features.",
        "Recommendation quality depends on good admin content setup.",
        "AI answers depend on external API availability and key configuration.",
        "Real-time chat is polling-based rather than fully push-based in the current implementation style.",
    ])
    r.h2("27.2 Future Improvements")
    r.ul([
        "Richer per-lesson quizzes and graded assignments",
        "Stronger analytics dashboards for learners and instructors",
        "Improved career comparison tools",
        "Smarter long-term recommendations based on learning history",
        "Enhanced Skill Exchange matching",
        "Mobile application versions",
        "Broader career library and multilingual support",
        "Stronger notification center and email alerts",
    ])

    # 28
    r.h1("28. CONCLUSION")
    r.p("SkillHub is a full-stack career-guided learning platform designed to solve a real problem: learners know they want growth, but they often do not know what to learn next.")
    r.p("The system combines:")
    r.ul([
        "Career guidance", "Skills assessment", "Personalized roadmaps", "Courses and lessons",
        "AI and instructor support", "Certificates and badges", "Peer collaboration",
        "Instructor authoring", "Admin quality control",
    ])
    r.p("Technically, SkillHub is built with React (Vite) on the frontend, Spring Boot (Java) on the backend, PostgreSQL as the database, JWT/Spring Security for access control, and Google Gemini for AI learning support.")
    r.p("Organizationally, three roles cooperate:")
    r.ul([
        "Admins define structure and quality gates.",
        "Instructors create and support learning content.",
        "Learners follow a personal path from career goal to measurable progress.",
    ])
    r.p("The heart of the system remains: Choose a career to check skills to find gaps to follow roadmap to learn courses to get help to finish and earn recognition to unlock the next step.")
    r.p("This makes SkillHub not only a course website, but a complete guided learning system suitable as a substantial academic/project demonstration.")

    # 29
    r.h1("29. REFERENCES / TOOLS SUMMARY")
    r.h2("29.1 Major Technologies")
    r.ul([
        "React.js", "Vite", "React Router DOM", "Axios", "Spring Boot", "Spring Security",
        "Spring Data JPA", "JWT (JJWT)", "Spring OAuth2 Client", "PostgreSQL", "Maven",
        "Java 21", "Google Gemini API", "Node.js / npm", "Git / GitHub",
    ])

    r.doc.core_properties.title = "SkillHub_Project_Report"
    r.doc.core_properties.author = "Group 1 (Gp1)"
    r.doc.save(str(OUT1))
    shutil.copyfile(OUT1, OUT2)
    return r.fig_count


if __name__ == "__main__":
    n = build()
    print("figures", n)
    print("saved", OUT1)
    print("copy", OUT2)
