package com.example.backend.instructor;

import com.example.backend.course.Course;
import com.example.backend.course.CourseRepository;
import com.example.backend.course.CourseService;
import com.example.backend.course.dto.CourseRequest;
import com.example.backend.user.entity.Role;
import com.example.backend.user.entity.User;
import com.example.backend.user.repository.UserRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

class InstructorServiceTest {

    private final CourseRepository courses = mock(CourseRepository.class);
    private final UserRepository users = mock(UserRepository.class);
    private final CourseService courseService = mock(CourseService.class);
    private final InstructorService service = new InstructorService(courses, courseService, users);

    private final User owner = User.builder().id(1L).email("owner@x.com").role(Role.INSTRUCTOR).build();
    private final User other = User.builder().id(2L).email("other@x.com").role(Role.INSTRUCTOR).build();
    private final User admin = User.builder().id(3L).email("admin@x.com").role(Role.ADMIN).build();
    private final Course course = Course.builder()
            .id(10L).title("Java").status("DRAFT").published(false).instructorId(1L).build();

    @BeforeEach
    void setUp() {
        when(users.findByEmail("owner@x.com")).thenReturn(Optional.of(owner));
        when(users.findByEmail("other@x.com")).thenReturn(Optional.of(other));
        when(users.findByEmail("admin@x.com")).thenReturn(Optional.of(admin));
        when(courses.findById(10L)).thenReturn(Optional.of(course));
        when(courses.findByInstructorId(1L)).thenReturn(List.of(course));
        when(courses.findByInstructorId(2L)).thenReturn(List.of());
        when(courses.save(any(Course.class))).thenAnswer(i -> i.getArgument(0));
    }

    private static CourseRequest request(String title, String status) {
        CourseRequest request = new CourseRequest();
        request.setTitle(title);
        request.setStatus(status);
        return request;
    }

    private static void assertForbidden(Runnable action) {
        assertThatThrownBy(action::run)
                .isInstanceOfSatisfying(ResponseStatusException.class,
                        e -> assertThat(e.getStatusCode()).isEqualTo(HttpStatus.FORBIDDEN));
    }

    @Test
    void instructorWithNoCoursesSeesNone() {
        assertThat(service.getMyCourses("other@x.com")).isEmpty();
        assertThat(service.getStats("other@x.com").toString()).doesNotContain("4.8");
        verify(courses, never()).findAll();
    }

    @Test
    void anotherInstructorCannotReadEditSubmitOrDelete() {
        assertForbidden(() -> service.getCourse(10L, "other@x.com"));
        assertForbidden(() -> service.updateCourse(10L, "other@x.com", request("Hijacked", null)));
        assertForbidden(() -> service.submitForApproval(10L, "other@x.com"));
        assertForbidden(() -> service.deleteCourse(10L, "other@x.com"));
        verify(courses, never()).save(any());
    }

    @Test
    void ownerAndAdminCanEdit() {
        service.updateCourse(10L, "owner@x.com", request("Java 2", null));
        service.updateCourse(10L, "admin@x.com", request("Java 3", null));

        assertThat(course.getTitle()).isEqualTo("Java 3");
    }

    @Test
    void instructorCannotPublishWithoutApproval() {
        assertForbidden(() -> service.updateCourse(10L, "owner@x.com", request("Java", "PUBLISHED")));
        assertForbidden(() -> service.createCourse("owner@x.com", request("New", "PUBLISHED")));
    }

    @Test
    void blankTitleDoesNotWipeTheCourseName() {
        service.updateCourse(10L, "owner@x.com", request("  ", null));

        assertThat(course.getTitle()).isEqualTo("Java");
    }

    @Test
    void courseWithoutADescriptionGetsAnEmptyOne() {
        service.createCourse("owner@x.com", request("New course", null));

        verify(courses).save(org.mockito.ArgumentMatchers.argThat(saved -> "".equals(saved.getDescription())));
    }

    @Test
    void onlyDraftOrRejectedCoursesCanBeDeletedByTheirInstructor() {
        course.setStatus("PUBLISHED");
        assertForbidden(() -> service.deleteCourse(10L, "owner@x.com"));

        course.setStatus("DRAFT");
        service.deleteCourse(10L, "owner@x.com");
        verify(courseService).deleteCourse(10L);
    }
}
