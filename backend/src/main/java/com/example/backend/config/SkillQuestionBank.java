package com.example.backend.config;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Scenario questions for the career skill check: for each skill one basic (1),
 * one applied (2) and one problem-solving (3) question.
 *
 * Each entry is written with the correct answer first; {@link #questions()}
 * spreads the correct answer across positions A to D.
 */
public final class SkillQuestionBank {

    public record Option(String key, String text) {}

    public record Question(String skill, int difficulty, String text, List<Option> options, String correctKey) {}

    private record Draft(String skill, int difficulty, String text, String correct, String[] wrong) {}

    private static final String[] KEYS = {"A", "B", "C", "D"};

    public static List<Question> questions() {
        List<Question> built = new ArrayList<>();
        Map<String, Integer> perSkill = new LinkedHashMap<>();
        List<Draft> drafts = drafts();
        for (Draft draft : drafts) {
            // Shift by skill as well as by question so no position pattern repeats from skill to skill.
            int skillIndex = perSkill.computeIfAbsent(draft.skill(), s -> perSkill.size());
            int correctAt = (skillIndex + draft.difficulty()) % KEYS.length;
            List<Option> options = new ArrayList<>();
            int wrong = 0;
            for (int i = 0; i < KEYS.length; i++) {
                options.add(new Option(KEYS[i], i == correctAt ? draft.correct() : draft.wrong()[wrong++]));
            }
            built.add(new Question(draft.skill(), draft.difficulty(), draft.text(), options, KEYS[correctAt]));
        }
        return built;
    }

    private static Draft q(String skill, int difficulty, String text, String correct, String... wrong) {
        return new Draft(skill, difficulty, text, correct, wrong);
    }

    private static List<Draft> drafts() {
        return List.of(
                q("Java", 1, "You want to store a list of student names that can grow while the program runs. What fits best?",
                        "An ArrayList of String", "A single String", "An int array of fixed size 10", "A boolean variable"),
                q("Java", 2, "Two String variables hold the same text but were created separately. How should you check that the text matches?",
                        "Call equals() on one with the other", "Compare them with ==", "Compare their variable names", "Call hashCode() and ignore the text"),
                q("Java", 3, "A loop removes items from an ArrayList while a for-each loop is reading it, and the program crashes. What is the right fix?",
                        "Use removeIf() or an Iterator's remove()", "Wrap the loop in an empty catch block", "Make the list variable final", "Increase the memory given to the program"),

                q("Spring Boot", 1, "What does Spring Boot mainly save you from when starting a web service?",
                        "Writing most of the setup and configuration by hand", "Learning Java", "Needing a database for any app", "Testing your code"),
                q("Spring Boot", 2, "A controller needs to use a service class. What is the usual Spring way to get it?",
                        "Receive it through the controller's constructor", "Create it with 'new' inside every request method", "Copy the service code into the controller", "Store it in a public static field you set by hand"),
                q("Spring Boot", 3, "A method saves an order, then fails while saving the payment, and the order stays in the database. What is the best fix?",
                        "Make the whole method @Transactional so both roll back", "Add @RestController to the method", "Save the payment first and ignore errors", "Restart the application after a failure"),

                q("SQL & PostgreSQL", 1, "You want only the customers who live in Yangon. Which part of a query does the filtering?",
                        "WHERE", "ORDER BY", "SELECT", "LIMIT"),
                q("SQL & PostgreSQL", 2, "You need every customer, including those who have never placed an order. Which join from customers to orders do you use?",
                        "LEFT JOIN", "INNER JOIN", "CROSS JOIN", "No join, only WHERE"),
                q("SQL & PostgreSQL", 3, "Searching a table of millions of users by email has become slow. What usually helps most?",
                        "Add an index on the email column", "Add ORDER BY email to the query", "Select every column instead of some", "Store the email in two columns"),

                q("REST APIs", 1, "An app wants to read a list of products without changing anything. Which HTTP method fits?",
                        "GET", "POST", "DELETE", "PATCH"),
                q("REST APIs", 2, "A client successfully creates a new account through your API. Which status code is the best reply?",
                        "201 Created", "404 Not Found", "500 Internal Server Error", "301 Moved Permanently"),
                q("REST APIs", 3, "A signed-in user asks for another user's private order. What should the API do?",
                        "Check ownership on the server and refuse access", "Return it, because the user is signed in", "Rely on the app hiding the button", "Return it with the status code 201"),

                q("Git & GitHub", 1, "What does a commit do?",
                        "Saves a snapshot of your staged changes with a message", "Uploads your files to a web host", "Deletes the old version of a file", "Installs the project's libraries"),
                q("Git & GitHub", 2, "You want to try a risky change without disturbing the working version. What do you do first?",
                        "Create a new branch", "Delete the main branch", "Edit directly on main and hope", "Rename the project folder"),
                q("Git & GitHub", 3, "A bad commit is already pushed to a branch your team shares. What is the safest way to undo it?",
                        "Use git revert to add a commit that reverses it", "Reset the branch and force push", "Delete the repository and start again", "Ask everyone to stop pulling"),

                q("JavaScript", 1, "What is JavaScript mostly used for on a web page?",
                        "Making the page respond to what the user does", "Choosing the fonts only", "Storing the page's domain name", "Compressing images on the server"),
                q("JavaScript", 2, "What is the result of [1, 2, 3].map(n => n * 2)?",
                        "A new array [2, 4, 6]", "The number 12", "The original array, changed to [2, 4, 6]", "undefined"),
                q("JavaScript", 3, "Code calls fetch() and prints the result on the next line, but sees a Promise instead of data. Why?",
                        "The request has not finished; the code must await it", "fetch only works with images", "The server always returns a Promise as its text", "The variable needs a longer name"),

                q("React.js", 1, "What is a component in React?",
                        "A reusable piece of the interface", "A database table", "A type of web server", "A style sheet file only"),
                q("React.js", 2, "A counter must update on screen each time a button is clicked. Where should the count live?",
                        "In state, for example with useState", "In a normal local variable", "In the page title only", "In a CSS class name"),
                q("React.js", 3, "A useEffect that loads a user keeps showing the old user after the userId changes. What is the likely cause?",
                        "userId is missing from the dependency list", "The component has too many divs", "useState was imported twice", "The effect should be written in CSS"),

                q("CSS & Tailwind", 1, "What is CSS responsible for on a web page?",
                        "How the page looks and is laid out", "Saving form data to a database", "Checking passwords", "Sending emails"),
                q("CSS & Tailwind", 2, "A layout must show three cards in a row on a laptop and one per row on a phone. What do you use?",
                        "A media query or responsive grid", "A separate website for phones", "Fixed widths in pixels for every card", "Spaces typed between the cards"),
                q("CSS & Tailwind", 3, "One style rule uses a class and another uses an element name, and both set the text colour. Which usually wins?",
                        "The class rule, because it is more specific", "The element rule, always", "Whichever has the longer name", "Neither, so the text is hidden"),

                q("TypeScript", 1, "What does TypeScript add to JavaScript?",
                        "Types that catch many mistakes before the code runs", "A built-in database", "Faster internet connections", "Automatic page design"),
                q("TypeScript", 2, "A property of an object may or may not be present. How do you say that in a type?",
                        "Put ? after the property name", "Give it the type never", "Write the name twice", "Leave the whole object untyped"),
                q("TypeScript", 3, "A value has the type string | number and you want to call toUpperCase(). What should you do?",
                        "First check that typeof value is 'string'", "Call it directly; TypeScript allows it", "Change every type to any", "Convert the file name to uppercase"),

                q("Python", 1, "What would you use to repeat an action for every item in a list?",
                        "A for loop", "An if statement", "An import line", "A comment"),
                q("Python", 2, "You have a list of prices and want only those above 100, as a new list. What is the neatest way?",
                        "[p for p in prices if p > 100]", "prices > 100", "prices.remove(100)", "for p in prices: pass"),
                q("Python", 3, "A function is defined as def add(item, items=[]). Why do items from earlier calls keep appearing?",
                        "The default list is created once and reused", "Python lists cannot be emptied", "The function name is reserved", "Each call copies the whole program"),

                q("Machine Learning", 1, "A system learns to spot spam from thousands of emails already marked spam or not. What kind of learning is this?",
                        "Supervised learning", "Unsupervised learning", "Manual data entry", "Database indexing"),
                q("Machine Learning", 2, "A model scores 99% on training data but 60% on new data. What is happening?",
                        "It is overfitting", "It is too simple to learn anything", "The new data is always wrong", "It needs a larger screen"),
                q("Machine Learning", 3, "Only 1 in 100 transactions is fraud, and a model that always says 'not fraud' is 99% accurate. What should you check instead?",
                        "How much of the real fraud it catches, and how often alarms are right", "Only the accuracy, since 99% is high", "How long the model's name is", "The number of columns in the file"),

                q("Data Visualization", 1, "Which chart best shows how sales changed month by month over a year?",
                        "A line chart", "A pie chart", "A single big number", "A word cloud"),
                q("Data Visualization", 2, "A bar chart's vertical axis starts at 95 instead of 0, and a small difference looks huge. What is the problem?",
                        "The chart exaggerates the difference and can mislead", "Bar charts cannot show numbers", "The bars need more colours", "Nothing; this is the standard way"),
                q("Data Visualization", 3, "You must show whether advertising spend and sales move together across 200 shops. What fits best?",
                        "A scatter plot", "A pie chart with 200 slices", "A line joining shops alphabetically", "A table of shop names only"),

                q("AWS Cloud", 1, "What is the main idea of using a cloud service such as AWS?",
                        "Renting computing and storage when you need it", "Buying your own servers for the office", "Working only without the internet", "Storing files on one personal laptop"),
                q("AWS Cloud", 2, "A website must store many user-uploaded photos cheaply and reliably. Which service fits best?",
                        "S3", "A Lambda function", "An IAM role", "CloudWatch"),
                q("AWS Cloud", 3, "An app on one server goes down whenever that data centre has trouble. What improves this most?",
                        "Run copies in several availability zones behind a load balancer", "Choose a longer server name", "Take a screenshot of the settings", "Turn the server off at night"),

                q("Docker & Kubernetes", 1, "What problem do containers mainly solve?",
                        "Running an app the same way on different machines", "Making screens look brighter", "Writing code without a computer", "Replacing the need for any testing"),
                q("Docker & Kubernetes", 2, "Data saved inside a container disappears when the container is replaced. What should you use?",
                        "A volume", "A longer image name", "More ports", "A second Dockerfile comment"),
                q("Docker & Kubernetes", 3, "In Kubernetes a pod keeps restarting right after it starts. What is the best first step?",
                        "Read the pod's logs and events", "Delete the whole cluster", "Add more copies of the pod", "Rename the namespace"),

                q("Linux & Bash", 1, "Which command lists the files in the current folder?",
                        "ls", "cd", "rm", "pwd"),
                q("Linux & Bash", 2, "A script fails with 'Permission denied' when you run it. What is the usual fix?",
                        "Make it executable with chmod +x", "Delete the script", "Move to a folder with a shorter name", "Rename it to end in .txt"),
                q("Linux & Bash", 3, "A server's disk is nearly full. Which approach finds what is using the space?",
                        "Use df to find the full disk, then du to find large folders", "Run ping until it answers", "Use echo on each file name", "Restart and assume it is fixed"),

                q("CI/CD", 1, "What does an automated pipeline typically do when someone pushes code?",
                        "Builds and tests it automatically", "Writes the next feature", "Deletes older commits", "Emails the code to customers"),
                q("CI/CD", 2, "Tests fail in the pipeline for a change. What should happen?",
                        "The change is blocked until it is fixed", "It is deployed anyway", "The tests are deleted", "The pipeline is turned off for good"),
                q("CI/CD", 3, "A new release might have hidden problems. Which way of releasing limits the damage?",
                        "Send it to a small share of users first and watch", "Release to everyone late on Friday", "Skip monitoring to save time", "Edit files directly on the live server"),

                q("Terraform", 1, "What is the idea of 'infrastructure as code'?",
                        "Describing servers and networks in files that can be reviewed and re-run", "Printing server settings on paper", "Setting up each server by clicking every time", "Writing app code on the server itself"),
                q("Terraform", 2, "Before changing real infrastructure, how do you see what Terraform intends to do?",
                        "Run terraform plan", "Run terraform destroy", "Delete the state file", "Run terraform apply and watch"),
                q("Terraform", 3, "Several teammates run Terraform on the same project. How should the state file be kept?",
                        "In shared remote storage with locking", "A separate copy on each laptop", "Pasted into the team chat", "Deleted after every run"),

                q("Cloud Security", 1, "What does the principle of least privilege mean?",
                        "Give only the access needed to do the job", "Give everyone admin rights to save time", "Share one password across the team", "Remove all passwords"),
                q("Cloud Security", 2, "A secret key was accidentally pushed to a public repository. What should you do first?",
                        "Revoke the key and create a new one", "Delete the file in a later commit and carry on", "Make the commit message vague", "Wait to see if anyone uses it"),
                q("Cloud Security", 3, "A database must be reachable by your app but not by the public. What is the best setup?",
                        "A private network that allows connections only from the app", "A public address with a simple password", "A public address on an unusual port number", "Open to all, with the address kept secret"),

                q("FastAPI", 1, "What is FastAPI used for?",
                        "Building web APIs in Python", "Editing photos", "Designing logos", "Managing Wi-Fi networks"),
                q("FastAPI", 2, "How do you make FastAPI check that a request body has a name and a numeric age?",
                        "Define a Pydantic model with those typed fields", "Print the body and read it yourself", "Put the rules in the file name", "Accept everything as one string"),
                q("FastAPI", 3, "An async endpoint calls a slow blocking function and other requests start waiting. Why?",
                        "The blocking call holds up the event loop", "FastAPI serves only one request per day", "The URL is too long", "Python cannot run web servers"),

                q("React Native", 1, "What is the main benefit of React Native?",
                        "One codebase can produce both Android and iOS apps", "It removes the need for any testing", "It only builds desktop spreadsheets", "It turns phones into web servers"),
                q("React Native", 2, "A screen must show thousands of items and scroll smoothly. What should you use?",
                        "FlatList", "A ScrollView holding every item", "One very long Text element", "A separate screen for each item"),
                q("React Native", 3, "An app must still show saved notes with no internet connection. What is needed?",
                        "Store a copy on the device and sync later", "Ask the user to move closer to Wi-Fi", "Reload from the server every second", "Keep the notes only in screen state"),

                q("Flutter", 1, "In Flutter, what are screens mainly built from?",
                        "Widgets", "HTML tags", "Database rows", "Spreadsheet cells"),
                q("Flutter", 2, "A value shown on screen changes inside a StatefulWidget. What makes the screen update?",
                        "Changing it inside setState()", "Changing the variable silently", "Restarting the phone", "Renaming the widget"),
                q("Flutter", 3, "A Row shows a yellow-and-black overflow warning because a long text does not fit. What is the usual fix?",
                        "Wrap the text in Expanded or Flexible", "Add more text to the Row", "Hide the warning with a screenshot", "Put the Row inside another Row"),

                q("Software Testing", 1, "What is the main purpose of testing software?",
                        "Find problems before users do", "Make the code longer", "Prove that no change is ever needed", "Replace the design stage"),
                q("Software Testing", 2, "A field accepts ages from 18 to 60. Which set of test values is most useful?",
                        "17, 18, 60 and 61", "30 only", "25, 30, 35 and 40", "The tester's own age"),
                q("Software Testing", 3, "A test passes on some runs and fails on others with no code change. What is the best response?",
                        "Find the unstable cause, such as timing or shared data", "Run it until it passes", "Delete every test in the project", "Report the product as finished"),

                q("UI/UX Design", 1, "What is a wireframe for?",
                        "Planning layout and flow before the visual details", "Storing the app's data", "Writing the server code", "Measuring internet speed"),
                q("UI/UX Design", 2, "Light grey text on a white background looks stylish but people cannot read it. What is the problem?",
                        "Not enough colour contrast", "Too many pages", "The file is too small", "The text is in the wrong language"),
                q("UI/UX Design", 3, "Many users give up on your sign-up form. What is the best next step?",
                        "Watch users try it and find where they get stuck", "Make the button bigger and assume it is fixed", "Add more required fields", "Ask only the team that built it")
        );
    }

    private SkillQuestionBank() {}
}
