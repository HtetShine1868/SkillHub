package com.example.backend.config;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Career discovery questions. Written for people with no tech background:
 * interests, strengths, working style, and a few everyday tech situations.
 *
 * Each option adds points (1 to 5) to the careers it points towards.
 * DiscoveryQuestionBankTest checks that consistent answers lead to the matching career.
 */
public final class DiscoveryQuestionBank {

    /** The careers an option can point towards, by their seeded names. */
    public enum Path {
        BACKEND("Backend Developer"),
        FRONTEND("Frontend Developer"),
        FULLSTACK("Full Stack Engineer"),
        DATA("Data Scientist"),
        DEVOPS("DevOps Engineer"),
        CLOUD("Cloud Architect"),
        ML("ML Engineer"),
        MOBILE("Mobile Developer"),
        QA("QA Engineer"),
        SECURITY("Cybersecurity Analyst"),
        ANALYST("Data Analyst"),
        UX("UI/UX Designer");

        private final String careerName;

        Path(String careerName) {
            this.careerName = careerName;
        }

        public String careerName() {
            return careerName;
        }
    }

    public record Option(String label, Map<Path, Integer> weights) {}

    public record Question(String section, String text, List<Option> options) {}

    private static final String INTERESTS = "Your interests";
    private static final String STRENGTHS = "Your strengths";
    private static final String STYLE = "How you work";
    private static final String EVERYDAY = "Tech in everyday life";

    public static List<Question> questions() {
        return List.of(
                // ── Interests ──
                q(INTERESTS, "You have a free weekend. Which sounds most fun?",
                        o("Making something look good: a poster, a room, a photo edit", Path.UX, 5, Path.FRONTEND, 3),
                        o("Solving puzzles, riddles or strategy games", Path.BACKEND, 4, Path.SECURITY, 3, Path.ML, 2, Path.QA, 2),
                        o("Setting up or fixing gadgets", Path.DEVOPS, 4, Path.CLOUD, 4, Path.SECURITY, 2),
                        o("Finding out why things happen in the world", Path.ANALYST, 4, Path.DATA, 4, Path.ML, 2),
                        o("Starting a little project and finishing it", Path.FULLSTACK, 5, Path.MOBILE, 3, Path.FRONTEND, 2)),
                q(INTERESTS, "Which school subject or topic did you enjoy most?",
                        o("Art, design or media", Path.UX, 5, Path.FRONTEND, 4, Path.MOBILE, 2),
                        o("Maths or statistics", Path.DATA, 5, Path.ML, 5, Path.ANALYST, 3, Path.BACKEND, 2),
                        o("Science experiments, where you test and check", Path.QA, 5, Path.DATA, 2, Path.ML, 2, Path.SECURITY, 2),
                        o("Business, economics or social studies", Path.ANALYST, 5, Path.UX, 2),
                        o("Computing or practical technology", Path.BACKEND, 3, Path.DEVOPS, 3, Path.CLOUD, 3, Path.FULLSTACK, 3, Path.SECURITY, 2)),
                q(INTERESTS, "What would you be proudest of one year from now?",
                        o("A phone app my friends really use", Path.MOBILE, 5, Path.FULLSTACK, 2),
                        o("A website people say looks and feels great", Path.FRONTEND, 5, Path.UX, 3),
                        o("A smart tool that predicts or recommends things", Path.ML, 5, Path.DATA, 3),
                        o("Something that keeps people's accounts safe", Path.SECURITY, 5, Path.QA, 2),
                        o("A system that stays fast even when thousands use it", Path.CLOUD, 5, Path.BACKEND, 4, Path.DEVOPS, 3)),
                q(INTERESTS, "Which headline would you click first?",
                        o("How hackers got into a famous company", Path.SECURITY, 5),
                        o("A new AI can now do something surprising", Path.ML, 5, Path.DATA, 2),
                        o("Why everyone is talking about an app's new look", Path.UX, 4, Path.MOBILE, 3, Path.FRONTEND, 3),
                        o("What the numbers really say about young people", Path.ANALYST, 5, Path.DATA, 4),
                        o("How a website survived a huge sale day", Path.CLOUD, 5, Path.DEVOPS, 4, Path.BACKEND, 3)),
                q(INTERESTS, "What would you most like technology to help you do?",
                        o("Express creative ideas", Path.FRONTEND, 4, Path.UX, 4),
                        o("Turn my own idea into a working product", Path.FULLSTACK, 5, Path.MOBILE, 3),
                        o("Understand information and make better choices", Path.ANALYST, 4, Path.DATA, 4),
                        o("Do repetitive work automatically", Path.DEVOPS, 5, Path.BACKEND, 3, Path.QA, 2),
                        o("Protect people from scams and harm", Path.SECURITY, 5, Path.QA, 2)),

                // ── Strengths ──
                q(STRENGTHS, "What do friends or family usually ask you to help with?",
                        o("Choosing colours, layouts or how something should look", Path.UX, 4, Path.FRONTEND, 4),
                        o("Fixing their phone, Wi-Fi or computer", Path.DEVOPS, 3, Path.CLOUD, 3, Path.SECURITY, 3, Path.MOBILE, 2),
                        o("Working through a tricky problem step by step", Path.BACKEND, 5, Path.FULLSTACK, 2, Path.ML, 2),
                        o("Making sense of information and explaining it", Path.ANALYST, 5, Path.DATA, 3),
                        o("Checking their work for mistakes", Path.QA, 5, Path.ANALYST, 1)),
                q(STRENGTHS, "Which strength sounds most like you?",
                        o("I notice small mistakes other people miss", Path.QA, 5, Path.SECURITY, 3),
                        o("I have a good eye for what looks right", Path.UX, 5, Path.FRONTEND, 4, Path.MOBILE, 2),
                        o("I think logically and like clear rules", Path.BACKEND, 5, Path.DEVOPS, 2, Path.ML, 2),
                        o("I'm comfortable with numbers and patterns", Path.DATA, 5, Path.ANALYST, 4, Path.ML, 4),
                        o("I can pick up a bit of everything", Path.FULLSTACK, 5, Path.MOBILE, 2, Path.DEVOPS, 2)),
                q(STRENGTHS, "A group plan keeps going wrong. What do you naturally do?",
                        o("Find the real cause and fix it properly", Path.BACKEND, 4, Path.DEVOPS, 2, Path.SECURITY, 2),
                        o("Write a checklist so it doesn't happen again", Path.QA, 5, Path.DEVOPS, 3, Path.CLOUD, 1),
                        o("Look at what happened before and spot the pattern", Path.ANALYST, 4, Path.DATA, 4, Path.ML, 2),
                        o("Ask people how it feels for them", Path.UX, 5),
                        o("Try a quick new version and improve as I go", Path.FULLSTACK, 4, Path.FRONTEND, 3, Path.MOBILE, 3)),
                q(STRENGTHS, "Which would you most enjoy practising?",
                        o("Sketching ideas on paper", Path.UX, 5),
                        o("Arranging files, tools or schedules neatly", Path.CLOUD, 4, Path.DEVOPS, 3),
                        o("Spotting tricks and weak points", Path.SECURITY, 5, Path.QA, 3),
                        o("Teaching a computer using lots of examples", Path.ML, 5, Path.DATA, 2),
                        o("Making buttons and screens respond nicely", Path.FRONTEND, 4, Path.MOBILE, 5)),
                q(STRENGTHS, "When you explain an idea, you usually...",
                        o("Draw it or show what it would look like", Path.UX, 4, Path.FRONTEND, 3),
                        o("Use numbers or a chart", Path.ANALYST, 5, Path.DATA, 4),
                        o("Break it into ordered steps", Path.BACKEND, 3, Path.DEVOPS, 3, Path.QA, 3),
                        o("Show a quick working example", Path.FULLSTACK, 4, Path.MOBILE, 3, Path.ML, 1),
                        o("Describe how all the parts connect", Path.CLOUD, 5, Path.BACKEND, 2, Path.FULLSTACK, 2)),

                // ── Working style ──
                q(STYLE, "Where do you get your best energy?",
                        o("Quiet time to focus on my own", Path.BACKEND, 3, Path.ML, 3, Path.SECURITY, 2, Path.DATA, 2),
                        o("Talking with people and hearing their views", Path.UX, 4, Path.ANALYST, 3),
                        o("Building something with a small team", Path.FULLSTACK, 3, Path.MOBILE, 3, Path.FRONTEND, 3),
                        o("Being the person people call when something breaks", Path.DEVOPS, 4, Path.CLOUD, 2, Path.SECURITY, 2, Path.QA, 1)),
                q(STYLE, "What do you pay attention to first?",
                        o("The exact details and facts", Path.QA, 4, Path.SECURITY, 3, Path.ANALYST, 2),
                        o("The big picture and how things fit together", Path.CLOUD, 4, Path.FULLSTACK, 3),
                        o("New possibilities to try", Path.ML, 3, Path.MOBILE, 3, Path.UX, 2, Path.DATA, 2),
                        o("Practical steps to get it working now", Path.DEVOPS, 3, Path.BACKEND, 2, Path.FRONTEND, 3, Path.FULLSTACK, 2)),
                q(STYLE, "When you make a decision, what matters most?",
                        o("What the evidence shows", Path.DATA, 4, Path.ANALYST, 4, Path.ML, 2),
                        o("What is logical and consistent", Path.BACKEND, 4, Path.CLOUD, 3),
                        o("How it will feel for the people affected", Path.UX, 5, Path.FRONTEND, 2, Path.MOBILE, 2),
                        o("What could go wrong", Path.SECURITY, 4, Path.QA, 4, Path.DEVOPS, 1)),
                q(STYLE, "Which way of working suits you best?",
                        o("A clear plan and a list to tick off", Path.QA, 3, Path.CLOUD, 3, Path.ANALYST, 2, Path.BACKEND, 2),
                        o("Stay flexible: try, learn, adjust", Path.FRONTEND, 3, Path.MOBILE, 3, Path.FULLSTACK, 3),
                        o("Keep digging until I find the answer", Path.ML, 4, Path.DATA, 3, Path.SECURITY, 2),
                        o("Set things up once so they run by themselves", Path.DEVOPS, 5, Path.CLOUD, 3)),

                // ── Everyday tech situations ──
                q(EVERYDAY, "Think of a food delivery app. Which part would you most like to work on?",
                        o("How the screens look and how easy ordering feels", Path.UX, 5, Path.FRONTEND, 3),
                        o("The app people install on their phones", Path.MOBILE, 5),
                        o("Behind the scenes: saving orders and handling payments", Path.BACKEND, 5, Path.FULLSTACK, 2),
                        o("Keeping it working when everyone orders at dinner time", Path.CLOUD, 4, Path.DEVOPS, 4),
                        o("Studying what people order to guide the business", Path.ANALYST, 5, Path.DATA, 3)),
                q(EVERYDAY, "The same app needs more help. Which job would you take?",
                        o("Try everything and find what's broken before customers do", Path.QA, 5),
                        o("Stop strangers getting into other people's accounts", Path.SECURITY, 5),
                        o("Make it guess what each person would like to eat", Path.ML, 5, Path.DATA, 4),
                        o("Add a whole new feature, from the screen to the saved data", Path.FULLSTACK, 5),
                        o("Build the website that restaurants and customers use", Path.FRONTEND, 5, Path.FULLSTACK, 2)),
                q(EVERYDAY, "An app you use suddenly stops working. What are you curious about?",
                        o("Exactly which taps make it break", Path.QA, 5, Path.MOBILE, 2),
                        o("Whether the computers running it got overloaded", Path.CLOUD, 4, Path.DEVOPS, 4),
                        o("Whether someone attacked it", Path.SECURITY, 5),
                        o("What went wrong with its rules or saved information", Path.BACKEND, 5, Path.FULLSTACK, 2),
                        o("How the screen could have explained it better", Path.UX, 4, Path.FRONTEND, 3)),
                q(EVERYDAY, "Which would you like to learn first?",
                        o("Make a web page look and react the way I want", Path.FRONTEND, 5, Path.UX, 1),
                        o("Make my own app for my phone", Path.MOBILE, 5, Path.FULLSTACK, 1),
                        o("Get answers out of a big table of information", Path.ANALYST, 4, Path.DATA, 3, Path.BACKEND, 2),
                        o("Teach a computer to recognise pictures", Path.ML, 5, Path.DATA, 2),
                        o("Make a computer do boring tasks for me", Path.DEVOPS, 5, Path.BACKEND, 2, Path.QA, 2))
        );
    }

    private static Question q(String section, String text, Option... options) {
        return new Question(section, text, List.of(options));
    }

    private static Option o(String label, Object... pathAndPoints) {
        Map<Path, Integer> weights = new LinkedHashMap<>();
        for (int i = 0; i < pathAndPoints.length; i += 2) {
            weights.put((Path) pathAndPoints[i], (Integer) pathAndPoints[i + 1]);
        }
        return new Option(label, weights);
    }

    private DiscoveryQuestionBank() {}
}
