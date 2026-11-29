package com.example.backend.roadmap;

import com.example.backend.career.*;
import com.example.backend.course.*;
import com.example.backend.enrollment.Enrollment;
import com.example.backend.enrollment.EnrollmentRepository;
import com.example.backend.skill.Skill;
import com.example.backend.skill.UserSkillRepository;
import com.example.backend.user.entity.User;
import com.example.backend.user.repository.UserRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.InOrder;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.anyList;
import static org.mockito.Mockito.*;

class RoadmapServiceTest {

    private final RoadmapItemRepository items = mock(RoadmapItemRepository.class);
    private final CareerRepository careers = mock(CareerRepository.class);
    private final CareerSkillRepository careerSkills = mock(CareerSkillRepository.class);
    private final UserSkillRepository userSkills = mock(UserSkillRepository.class);
    private final CourseRepository courses = mock(CourseRepository.class);
    private final CourseSkillRepository courseSkills = mock(CourseSkillRepository.class);
    private final CoursePrerequisiteRepository prerequisites = mock(CoursePrerequisiteRepository.class);
    private final EnrollmentRepository enrollments = mock(EnrollmentRepository.class);
    private final UserRepository users = mock(UserRepository.class);

    private final RoadmapService service = new RoadmapService(
            items, careers, careerSkills, userSkills, courses, courseSkills, prerequisites, enrollments, users);

    private final User user = User.builder().id(7L).build();
    private final Career backend = Career.builder().id(1L).name("Backend Developer").build();
    private final Course javaCourse = course(10L, "Java Fundamentals");
    private final Course pythonCourse = course(20L, "FastAPI");
    private final List<RoadmapItem> stored = new ArrayList<>();

    private static Course course(Long id, String title) {
        return Course.builder().id(id).title(title).difficulty("BEGINNER").published(true).status("PUBLISHED").build();
    }

    @BeforeEach
    @SuppressWarnings("unchecked")
    void setUp() {
        Skill java = Skill.builder().id(1L).name("Java").build();
        Skill fastApi = Skill.builder().id(2L).name("FastAPI").build();
        when(careers.findById(1L)).thenReturn(Optional.of(backend));
        when(careerSkills.findByCareerId(1L)).thenReturn(List.of(
                CareerSkill.builder().career(backend).skill(java).requiredLevel(3).importance(0.9).build(),
                CareerSkill.builder().career(backend).skill(fastApi).requiredLevel(2).importance(0.3).build()));
        when(courses.findAll()).thenReturn(List.of(javaCourse, pythonCourse));
        when(courseSkills.findAll()).thenReturn(List.of(
                CourseSkill.builder().course(javaCourse).skill(java).targetLevel(4).build(),
                CourseSkill.builder().course(pythonCourse).skill(fastApi).targetLevel(4).build()));
        // A tiny in-memory stand-in for the roadmap table.
        when(items.findByUserId(7L)).thenAnswer(i -> new ArrayList<>(stored));
        when(items.findByUserIdAndCareerIdOrderByOrderIndexAsc(7L, 1L)).thenAnswer(i -> new ArrayList<>(stored));
        when(items.saveAll(anyList())).thenAnswer(i -> {
            stored.addAll((List<RoadmapItem>) i.getArgument(0));
            return stored;
        });
        doAnswer(i -> {
            stored.clear();
            return null;
        }).when(items).deleteByUserIdAndCareerId(7L, 1L);
    }

    @Test
    void regeneratingKeepsTheTrackTheLearnerChose() {
        service.generateRoadmap(user, 1L, false, "Python");

        var again = service.generateRoadmap(user, 1L, false, null);

        assertThat(again.selectedTrack()).isEqualTo("Python");
        assertThat(again.nextCourseId()).isEqualTo(20L);
        assertThat(again.tracks()).containsExactly("Java", "Python");
    }

    @Test
    void regeneratingKeepsTheOriginalCreationTime() {
        service.generateRoadmap(user, 1L, false, null);
        LocalDateTime original = LocalDateTime.of(2025, 1, 1, 9, 0);
        stored.forEach(item -> item.setCreatedAt(original));

        service.generateRoadmap(user, 1L, false, null);

        assertThat(stored).extracting(RoadmapItem::getCreatedAt).containsOnly(original);
    }

    @Test
    void generationTakesAPerUserLockBeforeReadingTheRoadmap() {
        service.generateRoadmap(user, 1L, false, null);

        InOrder order = inOrder(users, items);
        order.verify(users).lockById(7L);
        order.verify(items).findByUserId(7L);
    }

    @Test
    void progressComesFromLiveEnrolments() {
        service.generateRoadmap(user, 1L, false, null);
        when(enrollments.findByUserId(7L)).thenReturn(List.of(Enrollment.builder()
                .user(user).course(javaCourse).completed(true).progressPercentage(100).build()));

        var roadmap = service.getRoadmap(user, 1L);

        assertThat(roadmap.progress()).isEqualTo(100);
        assertThat(service.listRoadmaps(user)).singleElement()
                .satisfies(s -> assertThat(s.complete()).isTrue());
    }

    @Test
    void unknownCareerIsRejected() {
        assertThatThrownBy(() -> service.generateRoadmap(user, 99L, false, null))
                .isInstanceOf(IllegalArgumentException.class);
    }
}
