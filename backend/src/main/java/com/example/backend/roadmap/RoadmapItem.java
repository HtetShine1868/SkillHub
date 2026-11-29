package com.example.backend.roadmap;

import com.example.backend.career.Career;
import com.example.backend.course.Course;
import com.example.backend.user.entity.User;
import jakarta.persistence.*;
import lombok.*;

import java.time.LocalDateTime;

@Entity
@Table(name = "roadmap_items")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class RoadmapItem {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "career_id", nullable = false)
    private Career career;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "course_id", nullable = false)
    private Course course;

    @Column(nullable = false)
    private Integer orderIndex;

    /**
     * Status: LOCKED, AVAILABLE, IN_PROGRESS, COMPLETED
     */
    @Column(nullable = false, length = 30)
    private String status;

    @Column(nullable = false)
    private Integer progress; // 0 to 100

    @Column(columnDefinition = "TEXT")
    private String reason; // Explanation of why it was recommended (spec §62)

    /** REQUIRED = skill gap; ALREADY_HAVE = user already meets this skill; CHOICE = pick one language/track */
    @Column(length = 20)
    @Builder.Default
    private String requirement = "REQUIRED";

    @Column(length = 40)
    private String choiceGroup;

    @Column(length = 40)
    private String choiceLabel;

    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;

    @PrePersist
    protected void onCreate() {
        if (createdAt == null) createdAt = LocalDateTime.now();
        updatedAt = LocalDateTime.now();
        if (progress == null) progress = 0;
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = LocalDateTime.now();
    }
}
