package com.example.backend.roadmap;

import com.example.backend.roadmap.RoadmapPlanner.CatalogCourse;
import com.example.backend.roadmap.RoadmapPlanner.Input;
import com.example.backend.roadmap.RoadmapPlanner.Plan;
import com.example.backend.roadmap.RoadmapPlanner.PlannedCourse;
import com.example.backend.roadmap.RoadmapPlanner.SkillNeed;
import com.example.backend.roadmap.RoadmapPlanner.Teaches;
import org.junit.jupiter.api.Test;

import java.util.*;

import static org.assertj.core.api.Assertions.assertThat;

class RoadmapPlannerTest {

    private static final long JAVA = 1, SPRING = 2, SQL = 3, FASTAPI = 4, PYTHON = 5, GIT = 6, UX = 7;

    private static final List<SkillNeed> BACKEND = List.of(
            new SkillNeed(JAVA, "Java", 4, 0.9),
            new SkillNeed(SPRING, "Spring Boot", 4, 0.85),
            new SkillNeed(SQL, "SQL & PostgreSQL", 3, 0.8),
            new SkillNeed(GIT, "Git & GitHub", 3, 0.7),
            new SkillNeed(FASTAPI, "FastAPI", 2, 0.35)
    );

    private static final List<CatalogCourse> CATALOG = List.of(
            course(10, "Java & Spring Boot Core", "INTERMEDIATE", List.of(11L, 20L),
                    new Teaches(JAVA, "Java", 4), new Teaches(SPRING, "Spring Boot", 4)),
            course(11, "SQL Masterclass", "BEGINNER", List.of(), new Teaches(SQL, "SQL & PostgreSQL", 3)),
            course(12, "Git for Teams", "BEGINNER", List.of(), new Teaches(GIT, "Git & GitHub", 3)),
            course(20, "Java Fundamentals", "BEGINNER", List.of(), new Teaches(JAVA, "Java", 4)),
            course(22, "FastAPI", "INTERMEDIATE", List.of(),
                    new Teaches(FASTAPI, "FastAPI", 4), new Teaches(PYTHON, "Python", 3))
    );

    private static CatalogCourse course(long id, String title, String difficulty, List<Long> prereqs, Teaches... teaches) {
        return new CatalogCourse(id, title, difficulty, List.of(teaches), prereqs);
    }

    private static Plan plan(Map<Long, Integer> levels, String track, List<CatalogCourse> catalog) {
        return RoadmapPlanner.plan(new Input("Backend Developer", BACKEND, catalog, levels, Set.of(), track));
    }

    private static List<Long> ids(Plan plan, String requirement) {
        return plan.courses().stream()
                .filter(c -> c.requirement().equals(requirement))
                .map(PlannedCourse::courseId)
                .toList();
    }

    @Test
    void defaultTrackCoursesAreRequiredAndOtherTracksAreOptional() {
        Plan plan = plan(Map.of(), null, CATALOG);

        assertThat(plan.selectedTrack()).isEqualTo("Java");
        assertThat(ids(plan, "REQUIRED")).contains(20L, 10L, 11L, 12L).doesNotContain(22L);
        assertThat(ids(plan, "CHOICE")).containsExactly(22L);
    }

    @Test
    void chosenTrackSwapsWhichCoursesAreRequired() {
        Plan plan = plan(Map.of(), "Python", CATALOG);

        assertThat(plan.selectedTrack()).isEqualTo("Python");
        assertThat(ids(plan, "REQUIRED")).contains(22L, 11L, 12L).doesNotContain(10L, 20L);
        assertThat(ids(plan, "CHOICE")).contains(10L, 20L);
    }

    @Test
    void measuredStrengthPicksTheTrackWhenNothingWasChosen() {
        Plan plan = plan(Map.of(PYTHON, 3, FASTAPI, 1), null, CATALOG);

        assertThat(plan.selectedTrack()).isEqualTo("Python");
    }

    @Test
    void prerequisitesComeBeforeTheCoursesThatNeedThem() {
        List<Long> required = ids(plan(Map.of(), "Java", CATALOG), "REQUIRED");

        assertThat(required.indexOf(20L)).isLessThan(required.indexOf(10L));
        assertThat(required.indexOf(11L)).isLessThan(required.indexOf(10L));
    }

    @Test
    void samePlanRegardlessOfCatalogOrder() {
        List<CatalogCourse> shuffled = new ArrayList<>(CATALOG);
        Collections.reverse(shuffled);
        List<SkillNeed> reversedNeeds = new ArrayList<>(BACKEND);
        Collections.reverse(reversedNeeds);

        Plan a = plan(Map.of(), null, CATALOG);
        Plan b = RoadmapPlanner.plan(new Input("Backend Developer", reversedNeeds, shuffled, Map.of(), Set.of(), null));

        assertThat(b.courses()).isEqualTo(a.courses());
    }

    @Test
    void courseAtOrBelowTheLearnersLevelIsAlreadyCovered() {
        Plan plan = plan(Map.of(SQL, 3), null, CATALOG);

        assertThat(ids(plan, "ALREADY_HAVE")).contains(11L);
        assertThat(ids(plan, "REQUIRED")).doesNotContain(11L);
    }

    @Test
    void completedCourseStaysOnTheRequiredPathSoItCountsAsProgress() {
        Plan plan = RoadmapPlanner.plan(new Input(
                "Backend Developer", BACKEND, CATALOG, Map.of(GIT, 5), Set.of(12L), null));

        assertThat(ids(plan, "REQUIRED")).contains(12L);
    }

    @Test
    void skillsWithNoCourseAreReported() {
        List<SkillNeed> needs = new ArrayList<>(BACKEND);
        needs.add(new SkillNeed(UX, "UI/UX Design", 3, 0.5));

        Plan plan = RoadmapPlanner.plan(new Input("Backend Developer", needs, CATALOG, Map.of(), Set.of(), null));

        assertThat(plan.uncoveredSkills()).containsExactly("UI/UX Design");
    }

    @Test
    void prerequisiteThatTeachesNoCareerSkillIsRequiredWhenItsCourseIs() {
        List<CatalogCourse> catalog = List.of(
                course(11, "SQL Masterclass", "BEGINNER", List.of(99L), new Teaches(SQL, "SQL & PostgreSQL", 3)),
                course(99, "Computer Basics", "BEGINNER", List.of(), new Teaches(500L, "Basics", 1))
        );

        Plan plan = plan(Map.of(), null, catalog);

        assertThat(ids(plan, "REQUIRED")).containsExactly(99L, 11L);
    }
}
