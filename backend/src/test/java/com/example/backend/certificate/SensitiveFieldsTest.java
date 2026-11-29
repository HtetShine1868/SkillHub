package com.example.backend.certificate;

import com.example.backend.course.Course;
import com.example.backend.user.entity.User;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class SensitiveFieldsTest {

    private final ObjectMapper mapper = new ObjectMapper().registerModule(new JavaTimeModule());
    private final User user = User.builder()
            .id(1L).name("Ada").email("ada@example.com")
            .password("secret-hash").providerId("google-123")
            .build();
    private final Course course = Course.builder().id(2L).title("Java").build();

    @Test
    void certificatesNeverCarryCredentials() throws Exception {
        String json = mapper.writeValueAsString(
                Certificate.builder().certificateId("CERT-1").user(user).course(course).score(90.0).build());

        assertThat(json).doesNotContain("secret-hash", "google-123");
        // The frontend prints the learner's name on the certificate.
        assertThat(json).contains("Ada");
    }

    @Test
    void badgesNeverCarryCredentials() throws Exception {
        String json = mapper.writeValueAsString(
                Badge.builder().user(user).course(course).badgeType("GOLD").build());

        assertThat(json).doesNotContain("secret-hash", "google-123");
    }

    @Test
    void usersNeverSerialiseCredentials() throws Exception {
        assertThat(mapper.writeValueAsString(user)).doesNotContain("secret-hash", "google-123");
    }
}
