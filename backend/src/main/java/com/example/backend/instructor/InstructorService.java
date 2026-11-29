package com.example.backend.instructor;

import com.example.backend.course.Course;
import com.example.backend.course.CourseRepository;
import com.example.backend.course.CourseService;
import com.example.backend.course.dto.CourseRequest;
import com.example.backend.course.dto.CourseResponse;
import com.example.backend.instructor.dto.InstructorStatsResponse;
import com.example.backend.user.entity.Role;
import com.example.backend.user.entity.User;
import com.example.backend.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class InstructorService {

    /** Statuses an instructor may set; publishing and rejecting belong to admins. */
    private static final Set<String> INSTRUCTOR_STATUSES = Set.of("DRAFT", "PENDING_APPROVAL");

    private final CourseRepository courseRepository;
    private final CourseService courseService;
    private final UserRepository userRepository;

    public List<CourseResponse> getMyCourses(String email) {
        User user = requireUser(email);
        return courseRepository.findByInstructorId(user.getId()).stream()
                .map(courseService::toResponse)
                .toList();
    }

    public CourseResponse getCourse(Long courseId, String email) {
        return courseService.toResponse(requireOwnedCourse(courseId, requireUser(email)));
    }

    public CourseResponse createCourse(String email, CourseRequest request) {
        User user = requireUser(email);
        if (request.getTitle() == null || request.getTitle().isBlank()) {
            throw new IllegalArgumentException("Course title is required");
        }

        String status = request.getStatus() != null ? request.getStatus().toUpperCase() : "DRAFT";
        requireAllowedStatus(user, status);

        Course course = Course.builder()
                .title(request.getTitle().trim())
                .description(request.getDescription() != null ? request.getDescription() : "")
                .category(request.getCategory() != null ? request.getCategory() : "General")
                .difficulty(CourseService.normalizeDifficulty(request.getDifficulty()))
                .durationHours(request.getDurationHours() != null ? request.getDurationHours() : 10)
                .thumbnailUrl(request.getThumbnailUrl())
                .published("PUBLISHED".equals(status))
                .status(status)
                .instructorId(user.getId())
                .instructorName(user.getName())
                .rating(0.0)
                .enrollmentCount(0)
                .reviewCount(0)
                .build();

        return courseService.toResponse(courseRepository.save(course));
    }

    public CourseResponse updateCourse(Long courseId, String email, CourseRequest request) {
        User user = requireUser(email);
        Course course = requireOwnedCourse(courseId, user);

        String status = request.getStatus() == null ? null : request.getStatus().toUpperCase();
        // Echoing the current status back is not a status change.
        if (status != null && !status.equalsIgnoreCase(course.getStatus())) {
            requireAllowedStatus(user, status);
            course.setStatus(status);
            course.setPublished("PUBLISHED".equals(status));
        }

        if (request.getTitle() != null && !request.getTitle().isBlank()) course.setTitle(request.getTitle().trim());
        if (request.getDescription() != null) course.setDescription(request.getDescription());
        if (request.getCategory() != null) course.setCategory(request.getCategory());
        if (request.getDifficulty() != null) course.setDifficulty(CourseService.normalizeDifficulty(request.getDifficulty()));
        if (request.getDurationHours() != null) course.setDurationHours(request.getDurationHours());
        if (request.getThumbnailUrl() != null) course.setThumbnailUrl(request.getThumbnailUrl());

        return courseService.toResponse(courseRepository.save(course));
    }

    public CourseResponse submitForApproval(Long courseId, String email) {
        Course course = requireOwnedCourse(courseId, requireUser(email));

        course.setStatus("PENDING_APPROVAL");
        course.setPublished(false);
        course.setRejectionReason(null);

        return courseService.toResponse(courseRepository.save(course));
    }

    /** Instructors may remove work that was never live; published courses are an admin decision. */
    public void deleteCourse(Long courseId, String email) {
        User user = requireUser(email);
        Course course = requireOwnedCourse(courseId, user);
        boolean neverLive = "DRAFT".equalsIgnoreCase(course.getStatus())
                || "REJECTED".equalsIgnoreCase(course.getStatus());
        if (user.getRole() != Role.ADMIN && !neverLive) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN,
                    "Only draft or rejected courses can be deleted. Ask an admin to remove this one.");
        }
        courseService.deleteCourse(courseId);
    }

    public InstructorStatsResponse getStats(String email) {
        User user = requireUser(email);
        List<Course> courses = courseRepository.findByInstructorId(user.getId());

        int total = courses.size();
        int drafts = 0;
        int pending = 0;
        int published = 0;
        int rejected = 0;
        int totalEnrollments = 0;
        double sumRating = 0.0;
        int ratedCount = 0;

        for (Course c : courses) {
            String st = c.getStatus() != null
                    ? c.getStatus().toUpperCase()
                    : (Boolean.TRUE.equals(c.getPublished()) ? "PUBLISHED" : "DRAFT");
            switch (st) {
                case "PENDING_APPROVAL" -> pending++;
                case "PUBLISHED" -> published++;
                case "REJECTED" -> rejected++;
                default -> drafts++;
            }
            if (c.getEnrollmentCount() != null) {
                totalEnrollments += c.getEnrollmentCount();
            }
            if (c.getRating() != null && c.getRating() > 0) {
                sumRating += c.getRating();
                ratedCount++;
            }
        }

        double avgRating = ratedCount > 0 ? Math.round((sumRating / ratedCount) * 10.0) / 10.0 : 0.0;

        return new InstructorStatsResponse(
                total,
                drafts,
                pending,
                published,
                rejected,
                totalEnrollments,
                avgRating
        );
    }

    private User requireUser(String email) {
        return userRepository.findByEmail(email)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Please sign in."));
    }

    private Course requireOwnedCourse(Long courseId, User user) {
        Course course = courseRepository.findById(courseId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Course not found"));
        if (user.getRole() != Role.ADMIN && !user.getId().equals(course.getInstructorId())) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "This course belongs to another instructor.");
        }
        return course;
    }

    private void requireAllowedStatus(User user, String status) {
        if (user.getRole() != Role.ADMIN && !INSTRUCTOR_STATUSES.contains(status)) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN,
                    "Courses are published by an admin after review.");
        }
    }
}
