package com.example.backend.roadmap;

import com.example.backend.career.*;
import com.example.backend.course.*;
import com.example.backend.enrollment.Enrollment;
import com.example.backend.enrollment.EnrollmentRepository;
import com.example.backend.roadmap.dto.RoadmapResponse;
import com.example.backend.roadmap.dto.RoadmapResponse.RoadmapItemDto;
import com.example.backend.roadmap.dto.RoadmapSummary;
import com.example.backend.skill.UserSkill;
import com.example.backend.skill.UserSkillRepository;
import com.example.backend.user.entity.User;
import com.example.backend.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class RoadmapService {

    private static final String TRACK_GROUP = "starter-language";

    private final RoadmapItemRepository roadmapItemRepository;
    private final CareerRepository careerRepository;
    private final CareerSkillRepository careerSkillRepository;
    private final UserSkillRepository userSkillRepository;
    private final CourseRepository courseRepository;
    private final CourseSkillRepository courseSkillRepository;
    private final CoursePrerequisiteRepository prerequisiteRepository;
    private final EnrollmentRepository enrollmentRepository;
    private final UserRepository userRepository;

    /**
     * Generates a personalised roadmap. A learner may keep two career maps;
     * a third replaces the oldest one after the client confirms.
     *
     * @param track language or stack to follow; null keeps the learner's earlier choice
     */
    @Transactional
    public RoadmapResponse generateRoadmap(User user, Long careerId, boolean confirmed, String track) {
        Career career = requireCareer(careerId);
        // Serialises concurrent requests from the same learner so a roadmap cannot be written twice.
        userRepository.lockById(user.getId());
        prepareGenerationSlot(user, careerId, confirmed);
        buildRoadmap(user, career, track);
        return getRoadmap(user, careerId);
    }

    @Transactional(readOnly = true)
    public List<RoadmapSummary> listRoadmaps(User user) {
        return summariesFor(user);
    }

    @Transactional(readOnly = true)
    public RoadmapResponse getRoadmap(User user, Long careerId) {
        Career career = requireCareer(careerId);
        List<RoadmapItem> items =
                roadmapItemRepository.findByUserIdAndCareerIdOrderByOrderIndexAsc(user.getId(), careerId);

        Map<Long, List<Long>> prerequisites = prerequisiteMap();
        Progress progress = progressFor(user);
        List<RoadmapStatus.Entry> entries = entriesFor(items);
        Map<Long, RoadmapStatus.State> states =
                RoadmapStatus.resolve(entries, prerequisites, progress.completed(), progress.started());

        Map<Long, List<String>> skillNames = courseSkillRepository.findAll().stream()
                .sorted(Comparator.comparing(cs -> cs.getSkill().getId()))
                .collect(Collectors.groupingBy(cs -> cs.getCourse().getId(),
                        Collectors.mapping(cs -> cs.getSkill().getName(), Collectors.toList())));
        Map<Long, String> titles = items.stream().collect(Collectors.toMap(
                i -> i.getCourse().getId(), i -> i.getCourse().getTitle(), (a, b) -> a));

        List<RoadmapItemDto> dtos = items.stream().map(item -> {
            Course course = item.getCourse();
            RoadmapStatus.State state = states.get(course.getId());
            String lockedReason = state.blockedBy() == null
                    ? null
                    : "Complete " + titles.get(state.blockedBy()) + " first.";
            return new RoadmapItemDto(
                    item.getId(),
                    course.getId(),
                    course.getTitle(),
                    course.getDifficulty(),
                    course.getDurationHours(),
                    skillNames.getOrDefault(course.getId(), List.of()),
                    item.getOrderIndex(),
                    state.status(),
                    state.progress(),
                    item.getReason(),
                    item.getChoiceGroup(),
                    item.getChoiceLabel(),
                    item.getRequirement() == null ? RoadmapPlanner.REQUIRED : item.getRequirement(),
                    lockedReason,
                    course.getDescription()
            );
        }).toList();

        RoadmapItemDto next = dtos.stream()
                .filter(d -> RoadmapPlanner.REQUIRED.equals(d.requirement()) && "IN_PROGRESS".equals(d.status()))
                .findFirst()
                .or(() -> dtos.stream()
                        .filter(d -> RoadmapPlanner.REQUIRED.equals(d.requirement()) && "AVAILABLE".equals(d.status()))
                        .findFirst())
                .orElse(null);

        Set<String> present = items.stream()
                .map(RoadmapItem::getChoiceLabel)
                .filter(Objects::nonNull)
                .collect(Collectors.toSet());
        List<String> tracks = RoadmapPlanner.tracksFor(career.getName()).keySet().stream()
                .filter(present::contains)
                .toList();

        List<String> uncovered = items.isEmpty() ? List.of() : careerSkillRepository.findByCareerId(careerId).stream()
                .filter(need -> skillNames.values().stream().noneMatch(n -> n.contains(need.getSkill().getName())))
                .map(need -> need.getSkill().getName())
                .sorted()
                .toList();

        return new RoadmapResponse(
                career.getId(),
                career.getName(),
                RoadmapStatus.overallProgress(entries, progress.completed()),
                dtos,
                next == null ? null : next.courseId(),
                next == null ? null : next.courseTitle(),
                tracks.size() < 2 ? null : storedTrack(items),
                tracks.size() < 2 ? List.of() : tracks,
                uncovered
        );
    }

    private Career requireCareer(Long careerId) {
        return careerRepository.findById(careerId)
                .orElseThrow(() -> new IllegalArgumentException("Career not found"));
    }

    private void buildRoadmap(User user, Career career, String requestedTrack) {
        List<RoadmapItem> previous = roadmapItemRepository
                .findByUserIdAndCareerIdOrderByOrderIndexAsc(user.getId(), career.getId());
        // Read what must survive the rebuild before the old rows are removed.
        String track = requestedTrack != null && !requestedTrack.isBlank() ? requestedTrack : storedTrack(previous);
        LocalDateTime createdAt = previous.stream()
                .map(RoadmapItem::getCreatedAt)
                .filter(Objects::nonNull)
                .min(LocalDateTime::compareTo)
                .orElse(null);

        List<RoadmapPlanner.SkillNeed> needs = careerSkillRepository.findByCareerId(career.getId()).stream()
                .filter(cs -> cs.getSkill() != null)
                .map(cs -> new RoadmapPlanner.SkillNeed(
                        cs.getSkill().getId(),
                        cs.getSkill().getName(),
                        cs.getRequiredLevel() == null ? 1 : cs.getRequiredLevel(),
                        cs.getImportance() == null ? 0 : cs.getImportance()))
                .toList();

        Map<Long, Integer> levels = new HashMap<>();
        for (UserSkill skill : userSkillRepository.findByUserId(user.getId())) {
            levels.put(skill.getSkill().getId(), skill.getCurrentLevel());
        }

        Map<Long, List<RoadmapPlanner.Teaches>> teaches = courseSkillRepository.findAll().stream()
                .collect(Collectors.groupingBy(cs -> cs.getCourse().getId(),
                        Collectors.mapping(cs -> new RoadmapPlanner.Teaches(
                                cs.getSkill().getId(),
                                cs.getSkill().getName(),
                                cs.getTargetLevel() == null ? 1 : cs.getTargetLevel()), Collectors.toList())));
        Map<Long, List<Long>> prerequisites = prerequisiteMap();
        Map<Long, Course> courses = courseRepository.findAll().stream()
                .filter(RoadmapService::isPublished)
                .collect(Collectors.toMap(Course::getId, c -> c));
        List<RoadmapPlanner.CatalogCourse> catalog = courses.values().stream()
                .map(c -> new RoadmapPlanner.CatalogCourse(
                        c.getId(),
                        c.getTitle(),
                        c.getDifficulty(),
                        teaches.getOrDefault(c.getId(), List.of()),
                        prerequisites.getOrDefault(c.getId(), List.of())))
                .toList();

        Progress progress = progressFor(user);
        RoadmapPlanner.Plan plan = RoadmapPlanner.plan(new RoadmapPlanner.Input(
                career.getName(), needs, catalog, levels, progress.completed(), track));

        List<RoadmapStatus.Entry> entries = plan.courses().stream()
                .map(c -> new RoadmapStatus.Entry(c.courseId(), c.requirement()))
                .toList();
        Map<Long, RoadmapStatus.State> states =
                RoadmapStatus.resolve(entries, prerequisites, progress.completed(), progress.started());

        roadmapItemRepository.deleteByUserIdAndCareerId(user.getId(), career.getId());

        List<RoadmapItem> items = new ArrayList<>();
        int orderIndex = 1;
        for (RoadmapPlanner.PlannedCourse planned : plan.courses()) {
            RoadmapStatus.State state = states.get(planned.courseId());
            items.add(RoadmapItem.builder()
                    .user(user)
                    .career(career)
                    .course(courses.get(planned.courseId()))
                    .orderIndex(orderIndex++)
                    .status(state.status())
                    .progress(state.progress())
                    .reason(planned.reason())
                    .requirement(planned.requirement())
                    .choiceGroup(planned.track() == null ? null : TRACK_GROUP)
                    .choiceLabel(planned.track())
                    .createdAt(createdAt)
                    .build());
        }
        roadmapItemRepository.saveAll(items);
    }

    private void prepareGenerationSlot(User user, Long careerId, boolean confirmed) {
        List<RoadmapSummary> existing = summariesFor(user);
        if (existing.stream().anyMatch(s -> s.careerId().equals(careerId))) {
            return;
        }

        if (existing.size() == 1 && !confirmed) {
            RoadmapSummary first = existing.get(0);
            String reason = first.complete() ? "COMPLETE" : "INCOMPLETE";
            String message = first.complete()
                    ? "Your " + first.careerName() + " roadmap is complete. Generate another roadmap?"
                    : "Your " + first.careerName() + " roadmap is not complete yet. Are you sure you want to generate another roadmap?";
            throw new RoadmapConfirmRequiredException(message, reason, null, null, existing);
        }

        if (existing.size() >= 2) {
            RoadmapSummary oldest = existing.get(0);
            if (!confirmed) {
                throw new RoadmapConfirmRequiredException(
                        "You already have two roadmaps. Generating this one will replace "
                                + oldest.careerName() + ".",
                        "REPLACE",
                        oldest.careerId(),
                        oldest.careerName(),
                        existing
                );
            }
            roadmapItemRepository.deleteByUserIdAndCareerId(user.getId(), oldest.careerId());
        }
    }

    /** One summary per career, oldest first. */
    private List<RoadmapSummary> summariesFor(User user) {
        Map<Long, List<RoadmapItem>> byCareer = roadmapItemRepository.findByUserId(user.getId()).stream()
                .filter(item -> item.getCareer() != null)
                .collect(Collectors.groupingBy(item -> item.getCareer().getId(), TreeMap::new, Collectors.toList()));
        if (byCareer.isEmpty()) {
            return List.of();
        }
        Progress progress = progressFor(user);

        List<RoadmapSummary> summaries = new ArrayList<>();
        byCareer.forEach((careerId, items) -> {
            List<RoadmapStatus.Entry> entries = entriesFor(items);
            int total = (int) entries.stream().filter(RoadmapStatus::isRequired).count();
            int done = (int) entries.stream()
                    .filter(e -> RoadmapStatus.isRequired(e) && progress.completed().contains(e.courseId()))
                    .count();
            LocalDateTime created = items.stream()
                    .map(RoadmapItem::getCreatedAt)
                    .filter(Objects::nonNull)
                    .min(LocalDateTime::compareTo)
                    .orElse(null);
            summaries.add(new RoadmapSummary(
                    careerId,
                    items.get(0).getCareer().getName(),
                    RoadmapStatus.overallProgress(entries, progress.completed()),
                    done,
                    total,
                    done >= total,
                    created
            ));
        });
        summaries.sort(Comparator.comparing(RoadmapSummary::createdAt, Comparator.nullsLast(Comparator.naturalOrder())));
        return summaries;
    }

    private record Progress(Set<Long> completed, Map<Long, Integer> started) {}

    private Progress progressFor(User user) {
        Set<Long> completed = new HashSet<>();
        Map<Long, Integer> started = new HashMap<>();
        for (Enrollment enrollment : enrollmentRepository.findByUserId(user.getId())) {
            if (enrollment.getCourse() == null) {
                continue;
            }
            Long courseId = enrollment.getCourse().getId();
            if (Boolean.TRUE.equals(enrollment.getCompleted())) {
                completed.add(courseId);
            } else if (enrollment.getProgressPercentage() != null && enrollment.getProgressPercentage() > 0) {
                started.put(courseId, Math.min(99, enrollment.getProgressPercentage()));
            }
        }
        return new Progress(completed, started);
    }

    private Map<Long, List<Long>> prerequisiteMap() {
        return prerequisiteRepository.findAll().stream()
                .collect(Collectors.groupingBy(p -> p.getCourse().getId(),
                        Collectors.mapping(p -> p.getRequiredCourse().getId(), Collectors.toList())));
    }

    private static List<RoadmapStatus.Entry> entriesFor(List<RoadmapItem> items) {
        return items.stream()
                .map(i -> new RoadmapStatus.Entry(i.getCourse().getId(), i.getRequirement()))
                .toList();
    }

    /** The track the learner is following, read back from a saved roadmap. */
    private static String storedTrack(List<RoadmapItem> items) {
        return items.stream()
                .filter(i -> i.getChoiceLabel() != null && !RoadmapPlanner.CHOICE.equals(i.getRequirement()))
                .map(RoadmapItem::getChoiceLabel)
                .findFirst()
                .orElse(null);
    }

    private static boolean isPublished(Course course) {
        if (Boolean.FALSE.equals(course.getPublished())) {
            return false;
        }
        return course.getStatus() == null || "PUBLISHED".equalsIgnoreCase(course.getStatus());
    }
}
