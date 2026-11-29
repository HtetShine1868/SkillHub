package com.example.backend.roadmap;

import java.util.*;

/** Works out where the learner stands on each roadmap course, from live enrolment data. */
public final class RoadmapStatus {

    public record Entry(Long courseId, String requirement) {}

    public record State(String status, int progress, Long blockedBy) {}

    private RoadmapStatus() {
    }

    /**
     * @param completed courses the learner has finished
     * @param started   course id to percentage for unfinished courses with some progress
     */
    public static Map<Long, State> resolve(List<Entry> path, Map<Long, List<Long>> prerequisites,
                                           Set<Long> completed, Map<Long, Integer> started) {
        Set<Long> required = new HashSet<>();
        path.stream().filter(RoadmapStatus::isRequired).forEach(e -> required.add(e.courseId()));

        Map<Long, State> states = new LinkedHashMap<>();
        for (Entry entry : path) {
            Long id = entry.courseId();
            if (completed.contains(id)) {
                states.put(id, new State("COMPLETED", 100, null));
                continue;
            }
            int progress = started.getOrDefault(id, 0);
            if (progress > 0) {
                states.put(id, new State("IN_PROGRESS", progress, null));
                continue;
            }
            Long blocker = !isRequired(entry) ? null : prerequisites.getOrDefault(id, List.of()).stream()
                    .filter(p -> required.contains(p) && !completed.contains(p))
                    .sorted()
                    .findFirst()
                    .orElse(null);
            states.put(id, new State(blocker == null ? "AVAILABLE" : "LOCKED", 0, blocker));
        }
        return states;
    }

    /** Percentage of required courses finished. Optional and already-covered courses never count. */
    public static int overallProgress(List<Entry> path, Set<Long> completed) {
        if (path.isEmpty()) {
            return 0;
        }
        long required = path.stream().filter(RoadmapStatus::isRequired).count();
        if (required == 0) {
            return 100;
        }
        long done = path.stream().filter(e -> isRequired(e) && completed.contains(e.courseId())).count();
        return (int) (done * 100 / required);
    }

    public static boolean isRequired(Entry entry) {
        return entry.requirement() == null || RoadmapPlanner.REQUIRED.equals(entry.requirement());
    }
}
