package com.example.backend.roadmap;

import com.example.backend.roadmap.RoadmapStatus.Entry;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Map;
import java.util.Set;

import static org.assertj.core.api.Assertions.assertThat;

class RoadmapStatusTest {

    private static final List<Entry> PATH = List.of(
            new Entry(1L, "REQUIRED"),
            new Entry(2L, "REQUIRED"),
            new Entry(3L, "ALREADY_HAVE"),
            new Entry(4L, "CHOICE")
    );
    private static final Map<Long, List<Long>> PREREQS = Map.of(2L, List.of(1L));

    @Test
    void courseIsLockedUntilItsRequiredPrerequisiteIsDone() {
        var states = RoadmapStatus.resolve(PATH, PREREQS, Set.of(), Map.of());

        assertThat(states.get(2L).status()).isEqualTo("LOCKED");
        assertThat(states.get(2L).blockedBy()).isEqualTo(1L);
        assertThat(states.get(1L).status()).isEqualTo("AVAILABLE");
    }

    @Test
    void finishingThePrerequisiteUnlocksTheCourse() {
        var states = RoadmapStatus.resolve(PATH, PREREQS, Set.of(1L), Map.of());

        assertThat(states.get(1L).status()).isEqualTo("COMPLETED");
        assertThat(states.get(1L).progress()).isEqualTo(100);
        assertThat(states.get(2L).status()).isEqualTo("AVAILABLE");
    }

    @Test
    void startedCourseIsInProgress() {
        var states = RoadmapStatus.resolve(PATH, PREREQS, Set.of(), Map.of(1L, 40));

        assertThat(states.get(1L).status()).isEqualTo("IN_PROGRESS");
        assertThat(states.get(1L).progress()).isEqualTo(40);
    }

    @Test
    void progressCountsRequiredCoursesOnly() {
        assertThat(RoadmapStatus.overallProgress(PATH, Set.of(1L, 2L))).isEqualTo(100);
        assertThat(RoadmapStatus.overallProgress(PATH, Set.of(1L, 4L))).isEqualTo(50);
    }

    @Test
    void pathWithNothingRequiredIsComplete() {
        assertThat(RoadmapStatus.overallProgress(List.of(new Entry(3L, "ALREADY_HAVE")), Set.of())).isEqualTo(100);
        assertThat(RoadmapStatus.overallProgress(List.of(), Set.of())).isZero();
    }
}
