package com.example.backend.roadmap.dto;

import java.util.List;

public record RoadmapResponse(
        Long careerId,
        String careerName,
        Integer progress, // percentage of required courses completed
        List<RoadmapItemDto> items,
        Long nextCourseId,
        String nextCourseTitle,
        String selectedTrack,
        List<String> tracks,
        List<String> uncoveredSkills // career skills that no published course teaches
) {
    public record RoadmapItemDto(
            Long id,
            Long courseId,
            String courseTitle,
            String courseDifficulty,
            Integer courseDurationHours,
            List<String> skills,
            Integer orderIndex,
            String status,
            Integer progress,
            String reason,
            String choiceGroup,
            String choiceLabel,
            String requirement,
            String lockedReason,
            String courseDescription
    ) {}
}
