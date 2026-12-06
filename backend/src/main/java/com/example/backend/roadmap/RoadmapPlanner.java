package com.example.backend.roadmap;

import java.util.*;
import java.util.stream.Collectors;

/**
 * Decides which courses make up a roadmap.
 *
 * The result depends only on the catalogue, the career's skills, the learner's
 * levels and the chosen track. Ratings, enrolment counts and the order rows come
 * back from the database never change it.
 */
public final class RoadmapPlanner {

    public static final String REQUIRED = "REQUIRED";
    public static final String ALREADY_HAVE = "ALREADY_HAVE";
    public static final String CHOICE = "CHOICE";

    /** Level expected from a track course whose skill the career does not list. */
    private static final int DEFAULT_TRACK_LEVEL = 3;
    private static final String[] LEVEL_NAMES =
            {"none", "beginner", "elementary", "intermediate", "advanced", "expert"};

    public record SkillNeed(Long skillId, String name, int requiredLevel, double importance) {}

    public record Teaches(Long skillId, String skillName, int targetLevel) {}

    public record CatalogCourse(Long id, String title, String difficulty,
                                List<Teaches> teaches, List<Long> prerequisiteIds) {}

    public record Input(String careerName, List<SkillNeed> needs, List<CatalogCourse> catalog,
                        Map<Long, Integer> levels, Set<Long> completedCourseIds, String preferredTrack) {}

    public record PlannedCourse(Long courseId, String requirement, String track, String reason) {}

    public record Plan(List<PlannedCourse> courses, List<String> tracks,
                       String selectedTrack, List<String> uncoveredSkills) {}

    private RoadmapPlanner() {
    }

    /** Alternative language or stack tracks per career, in display order. */
    public static Map<String, Set<String>> tracksFor(String careerName) {
        String name = careerName == null ? "" : careerName.toLowerCase(Locale.ROOT);
        Map<String, Set<String>> tracks = new LinkedHashMap<>();
        if (name.contains("full stack") || name.contains("backend")) {
            // The testing course teaches Java APIs, so it belongs to the Java track only.
            tracks.put("Java", Set.of("java", "spring boot", "software testing"));
            // Full stack developers need JavaScript on every track, so only the server framework is optional.
            tracks.put("JavaScript", name.contains("full stack")
                    ? Set.of("node.js & express")
                    : Set.of("javascript", "node.js & express"));
            tracks.put("Python", Set.of("python", "fastapi"));
        } else if (name.contains("mobile")) {
            tracks.put("React Native", Set.of("react native"));
            tracks.put("Flutter", Set.of("flutter"));
        }
        return tracks;
    }

    /**
     * Skills that are normally learned before another one, by lower-case name. This only orders courses
     * that are already on the path (React after JavaScript); it never adds a course or locks one.
     */
    private static final Map<String, Set<String>> FOUNDATIONS = Map.ofEntries(
            Map.entry("react.js", Set.of("javascript", "css & tailwind")),
            Map.entry("react native", Set.of("react.js", "javascript")),
            Map.entry("typescript", Set.of("javascript")),
            Map.entry("node.js & express", Set.of("javascript")),
            Map.entry("graphql", Set.of("javascript")),
            Map.entry("spring boot", Set.of("java")),
            Map.entry("fastapi", Set.of("python")),
            Map.entry("machine learning", Set.of("python")),
            Map.entry("data visualization", Set.of("python")),
            Map.entry("docker & kubernetes", Set.of("linux & bash")),
            Map.entry("ansible", Set.of("linux & bash")),
            Map.entry("terraform", Set.of("aws cloud")),
            Map.entry("cloud security", Set.of("aws cloud")),
            Map.entry("ci/cd", Set.of("git & github"))
    );

    public static Plan plan(Input input) {
        Map<Long, CatalogCourse> catalog = new TreeMap<>();
        input.catalog().forEach(course -> catalog.put(course.id(), course));

        List<SkillNeed> needs = input.needs().stream()
                .sorted(Comparator.comparingDouble(SkillNeed::importance).reversed()
                        .thenComparing(SkillNeed::skillId))
                .toList();
        Map<Long, SkillNeed> needById = needs.stream()
                .collect(Collectors.toMap(SkillNeed::skillId, n -> n, (a, b) -> a, LinkedHashMap::new));

        Map<String, Set<String>> trackSkills = availableTracks(input.careerName(), catalog.values());
        String selected = selectTrack(input, trackSkills, needs);

        // Skills outside a track are shared by everyone; track skills are filled track by track.
        Set<Long> trackSkillIds = new HashSet<>();
        trackSkills.values().forEach(names ->
                names.forEach(n -> skillIdByName(n, catalog.values()).ifPresent(trackSkillIds::add)));

        Map<Long, String> picked = new LinkedHashMap<>(); // courseId -> track (null = shared)
        for (SkillNeed need : needs) {
            if (!trackSkillIds.contains(need.skillId())) {
                pick(need.skillId(), need.requiredLevel(), null, picked, catalog, needById.keySet());
            }
        }
        for (Map.Entry<String, Set<String>> track : trackSkills.entrySet()) {
            List<Long> ids = track.getValue().stream()
                    .map(n -> skillIdByName(n, catalog.values()))
                    .flatMap(Optional::stream)
                    .sorted(Comparator
                            .comparingDouble((Long id) -> needById.containsKey(id) ? needById.get(id).importance() : 0)
                            .reversed()
                            .thenComparing(id -> id))
                    .toList();
            for (Long skillId : ids) {
                int level = needById.containsKey(skillId)
                        ? needById.get(skillId).requiredLevel()
                        : DEFAULT_TRACK_LEVEL;
                pick(skillId, level, track.getKey(), picked, catalog, needById.keySet());
            }
        }

        // Everything on the chosen path brings its prerequisites with it.
        Deque<Long> queue = new ArrayDeque<>(picked.keySet().stream()
                .filter(id -> !isOtherTrack(picked.get(id), selected))
                .toList());
        Set<Long> prerequisiteOnly = new HashSet<>();
        while (!queue.isEmpty()) {
            for (Long prerequisiteId : catalog.get(queue.poll()).prerequisiteIds()) {
                if (!catalog.containsKey(prerequisiteId)) {
                    continue;
                }
                if (!picked.containsKey(prerequisiteId)) {
                    picked.put(prerequisiteId, null);
                    prerequisiteOnly.add(prerequisiteId);
                    queue.add(prerequisiteId);
                } else if (isOtherTrack(picked.get(prerequisiteId), selected)) {
                    picked.put(prerequisiteId, null);
                    queue.add(prerequisiteId);
                }
            }
        }

        Set<Long> pathIds = picked.keySet().stream()
                .filter(id -> !isOtherTrack(picked.get(id), selected))
                .collect(Collectors.toCollection(TreeSet::new));

        // Which skills each course is judged on: career skills plus the skills of its track.
        Set<Long> judged = new HashSet<>(needById.keySet());
        judged.addAll(trackSkillIds);

        Map<Long, String> requirement = new HashMap<>();
        Map<Long, String> reasons = new HashMap<>();
        List<Long> pureBackground = new ArrayList<>();
        for (Long id : pathIds) {
            CatalogCourse course = catalog.get(id);
            List<Teaches> relevant = course.teaches().stream()
                    .filter(t -> judged.contains(t.skillId()))
                    .sorted(Comparator.comparing(Teaches::skillId))
                    .toList();
            if (input.completedCourseIds().contains(id)) {
                requirement.put(id, REQUIRED);
                reasons.put(id, "You have completed this course.");
            } else if (relevant.isEmpty() && prerequisiteOnly.contains(id)) {
                pureBackground.add(id);
                requirement.put(id, ALREADY_HAVE);
            } else {
                // Explain the course by what it is mainly about: its highest target, then its rarest skill.
                Optional<Teaches> gap = relevant.stream()
                        .filter(t -> level(input, t.skillId()) < expected(t, needById))
                        .min(Comparator
                                .comparingInt((Teaches t) -> -t.targetLevel())
                                .thenComparingLong(t -> catalog.values().stream()
                                        .filter(c -> teaches(c, t.skillId())).count())
                                .thenComparing(Teaches::skillId));
                if (gap.isPresent()) {
                    Teaches t = gap.get();
                    requirement.put(id, REQUIRED);
                    reasons.put(id, "Takes your " + t.skillName() + " from "
                            + levelName(level(input, t.skillId())) + " to " + levelName(expected(t, needById)) + ".");
                } else {
                    requirement.put(id, ALREADY_HAVE);
                    reasons.put(id, "You already meet the level this course teaches"
                            + (relevant.isEmpty() ? "." : " for " + relevant.get(0).skillName() + "."));
                }
            }
        }

        // A background course is needed only when a course that depends on it is needed.
        boolean changed = true;
        while (changed) {
            changed = false;
            for (Long id : pureBackground) {
                if (REQUIRED.equals(requirement.get(id))) {
                    continue;
                }
                boolean unknown = catalog.get(id).teaches().isEmpty() || catalog.get(id).teaches().stream()
                        .anyMatch(t -> level(input, t.skillId()) < t.targetLevel());
                Optional<Long> dependent = pathIds.stream()
                        .filter(other -> REQUIRED.equals(requirement.get(other)))
                        .filter(other -> catalog.get(other).prerequisiteIds().contains(id))
                        .findFirst();
                if (unknown && dependent.isPresent()) {
                    requirement.put(id, REQUIRED);
                    reasons.put(id, "Needed before " + catalog.get(dependent.get()).title() + ".");
                    changed = true;
                }
            }
        }
        pureBackground.forEach(id -> reasons.putIfAbsent(id, "Background you do not need for this path."));

        List<PlannedCourse> result = new ArrayList<>();
        List<Long> ordered = order(pathIds, catalog, needById);
        for (String group : List.of(REQUIRED, ALREADY_HAVE)) {
            ordered.stream()
                    .filter(id -> group.equals(requirement.get(id)))
                    .forEach(id -> result.add(new PlannedCourse(id, group, picked.get(id), reasons.get(id))));
        }
        for (String track : trackSkills.keySet()) {
            Set<Long> ids = picked.keySet().stream()
                    .filter(id -> track.equals(picked.get(id)) && isOtherTrack(track, selected))
                    .collect(Collectors.toCollection(TreeSet::new));
            order(ids, catalog, needById).forEach(id -> result.add(new PlannedCourse(
                    id, CHOICE, track,
                    "Part of the " + track + " track. Switch to that track to make it required.")));
        }

        List<String> uncovered = needs.stream()
                .filter(need -> catalog.values().stream().noneMatch(c -> teaches(c, need.skillId())))
                .map(SkillNeed::name)
                .toList();

        return new Plan(result, List.copyOf(trackSkills.keySet()), selected, uncovered);
    }

    /** Tracks that have at least one course. A single remaining option is not a choice. */
    private static Map<String, Set<String>> availableTracks(String careerName, Collection<CatalogCourse> catalog) {
        Map<String, Set<String>> tracks = new LinkedHashMap<>();
        tracksFor(careerName).forEach((track, skills) -> {
            if (skills.stream().anyMatch(s -> skillIdByName(s, catalog).isPresent())) {
                tracks.put(track, skills);
            }
        });
        return tracks.size() < 2 ? new LinkedHashMap<>() : tracks;
    }

    /** An explicit choice wins, then the learner's strongest track, then what the career values most. */
    private static String selectTrack(Input input, Map<String, Set<String>> tracks, List<SkillNeed> needs) {
        for (String track : tracks.keySet()) {
            if (track.equalsIgnoreCase(input.preferredTrack())) {
                return track;
            }
        }
        String best = null;
        double bestStrength = -1;
        double bestImportance = -1;
        for (Map.Entry<String, Set<String>> track : tracks.entrySet()) {
            double strength = track.getValue().stream()
                    .map(n -> skillIdByName(n, input.catalog()))
                    .flatMap(Optional::stream)
                    .mapToInt(id -> level(input, id))
                    .max().orElse(0);
            double importance = needs.stream()
                    .filter(n -> track.getValue().contains(n.name().toLowerCase(Locale.ROOT)))
                    .mapToDouble(SkillNeed::importance)
                    .sum();
            if (strength > bestStrength || (strength == bestStrength && importance > bestImportance)) {
                best = track.getKey();
                bestStrength = strength;
                bestImportance = importance;
            }
        }
        return best;
    }

    /** Adds the best course for a skill, unless a course already picked teaches it far enough. */
    private static void pick(Long skillId, int level, String track, Map<Long, String> picked,
                             Map<Long, CatalogCourse> catalog, Set<Long> careerSkillIds) {
        List<CatalogCourse> candidates = catalog.values().stream()
                .filter(c -> teaches(c, skillId))
                .toList();
        if (candidates.isEmpty()) {
            return;
        }
        int reachable = Math.min(level, candidates.stream().mapToInt(c -> target(c, skillId)).max().orElse(0));
        boolean covered = picked.entrySet().stream()
                .filter(e -> e.getValue() == null || e.getValue().equals(track))
                .map(e -> catalog.get(e.getKey()))
                .anyMatch(c -> teaches(c, skillId) && target(c, skillId) >= reachable);
        if (covered) {
            return;
        }
        // Within one level of the target is close enough: do not add a long course on an unrelated skill
        // (Machine Learning for a Data Analyst) only to gain that last level.
        int floor = Math.max(1, level - 1);
        candidates.stream()
                .filter(c -> !picked.containsKey(c.id()))
                .min(Comparator
                        .comparingInt((CatalogCourse c) -> {
                            int reach = Math.min(target(c, skillId), level);
                            return reach >= floor ? 0 : level - reach;
                        })
                        .thenComparingLong(c -> c.teaches().stream()
                                .filter(t -> !careerSkillIds.contains(t.skillId())).count())
                        .thenComparingInt(c -> -Math.min(target(c, skillId), level))
                        .thenComparingInt(c -> c.teaches().size())
                        .thenComparingInt(c -> difficultyRank(c.difficulty()))
                        .thenComparing(CatalogCourse::id))
                .ifPresent(c -> picked.put(c.id(), track));
    }

    /** Prerequisites first; among courses that are ready, easier and more important ones lead. */
    private static List<Long> order(Set<Long> ids, Map<Long, CatalogCourse> catalog, Map<Long, SkillNeed> needs) {
        Comparator<Long> preference = Comparator
                .comparingInt((Long id) -> difficultyRank(catalog.get(id).difficulty()))
                .thenComparingDouble(id -> -importance(catalog.get(id), needs))
                .thenComparing(id -> id);

        Map<Long, Set<Long>> learnFirst = new HashMap<>();
        for (Long id : ids) {
            learnFirst.put(id, foundationCourses(catalog.get(id), ids, catalog));
        }

        Set<Long> remaining = new TreeSet<>(ids);
        List<Long> ordered = new ArrayList<>();
        while (!remaining.isEmpty()) {
            Long next = remaining.stream()
                    .filter(id -> catalog.get(id).prerequisiteIds().stream().noneMatch(remaining::contains))
                    .filter(id -> learnFirst.get(id).stream().noneMatch(remaining::contains))
                    .min(preference)
                    // Foundations are a preference, so drop them before giving up on real prerequisites.
                    .or(() -> remaining.stream()
                            .filter(id -> catalog.get(id).prerequisiteIds().stream().noneMatch(remaining::contains))
                            .min(preference))
                    // A prerequisite cycle in the data must not hang the request.
                    .orElseGet(() -> remaining.stream().min(preference).orElseThrow());
            remaining.remove(next);
            ordered.add(next);
        }
        return ordered;
    }

    /** Other courses in the set that teach a foundation of something this course teaches. */
    private static Set<Long> foundationCourses(CatalogCourse course, Set<Long> within, Map<Long, CatalogCourse> catalog) {
        Map<String, Integer> taught = new HashMap<>();
        course.teaches().forEach(t -> taught.merge(t.skillName().toLowerCase(Locale.ROOT), t.targetLevel(), Math::max));
        Set<String> foundations = new HashSet<>();
        for (String skill : taught.keySet()) {
            foundations.addAll(FOUNDATIONS.getOrDefault(skill, Set.of()));
        }

        Set<Long> result = new TreeSet<>();
        for (Long otherId : within) {
            CatalogCourse other = catalog.get(otherId);
            // The other course must be mainly about the foundation (its top skill), and teach it further than
            // this course does. A mobile course that touches JavaScript on the side is not a JavaScript course.
            int mainLevel = other.teaches().stream().mapToInt(Teaches::targetLevel).max().orElse(0);
            boolean teachesFoundation = other.teaches().stream()
                    .anyMatch(t -> foundations.contains(t.skillName().toLowerCase(Locale.ROOT))
                            && t.targetLevel() == mainLevel
                            && t.targetLevel() > taught.getOrDefault(t.skillName().toLowerCase(Locale.ROOT), 0));
            boolean dependsOnThis = other.prerequisiteIds().contains(course.id());
            if (!otherId.equals(course.id()) && teachesFoundation && !dependsOnThis) {
                result.add(otherId);
            }
        }
        return result;
    }

    private static boolean isOtherTrack(String track, String selected) {
        return track != null && !track.equals(selected);
    }

    private static double importance(CatalogCourse course, Map<Long, SkillNeed> needs) {
        return course.teaches().stream()
                .filter(t -> needs.containsKey(t.skillId()))
                .mapToDouble(t -> needs.get(t.skillId()).importance())
                .max().orElse(0);
    }

    private static Optional<Long> skillIdByName(String name, Collection<CatalogCourse> catalog) {
        return catalog.stream()
                .flatMap(c -> c.teaches().stream())
                .filter(t -> t.skillName().equalsIgnoreCase(name))
                .map(Teaches::skillId)
                .min(Long::compare);
    }

    private static boolean teaches(CatalogCourse course, Long skillId) {
        return course.teaches().stream().anyMatch(t -> t.skillId().equals(skillId));
    }

    private static int target(CatalogCourse course, Long skillId) {
        return course.teaches().stream()
                .filter(t -> t.skillId().equals(skillId))
                .mapToInt(Teaches::targetLevel)
                .max().orElse(0);
    }

    private static int expected(Teaches teaches, Map<Long, SkillNeed> needs) {
        SkillNeed need = needs.get(teaches.skillId());
        return Math.min(teaches.targetLevel(), need == null ? DEFAULT_TRACK_LEVEL : need.requiredLevel());
    }

    private static int level(Input input, Long skillId) {
        return input.levels().getOrDefault(skillId, 0);
    }

    private static String levelName(int level) {
        return LEVEL_NAMES[Math.max(0, Math.min(level, LEVEL_NAMES.length - 1))];
    }

    private static int difficultyRank(String difficulty) {
        return switch (difficulty == null ? "" : difficulty.toUpperCase(Locale.ROOT)) {
            case "BEGINNER" -> 0;
            case "ADVANCED" -> 2;
            case "EXPERT" -> 3;
            default -> 1;
        };
    }
}
