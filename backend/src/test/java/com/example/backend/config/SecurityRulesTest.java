package com.example.backend.config;

import com.example.backend.auth.security.CustomUserDetailsService;
import com.example.backend.auth.security.JwtAuthenticationFilter;
import com.example.backend.auth.security.JwtService;
import com.example.backend.auth.security.OAuth2SuccessHandler;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Import;
import org.springframework.http.HttpMethod;
import org.springframework.mock.web.MockServletContext;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.oauth2.client.registration.ClientRegistrationRepository;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import org.springframework.web.context.support.AnnotationConfigWebApplicationContext;
import org.springframework.web.servlet.config.annotation.EnableWebMvc;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mock;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.security.test.web.servlet.setup.SecurityMockMvcConfigurers.springSecurity;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.request;

/** Exercises the real access rules. There are no controllers, so an allowed request ends in 404. */
class SecurityRulesTest {

    @Configuration
    @EnableWebMvc
    @EnableWebSecurity
    @Import({SecurityConfig.class, CorsConfig.class})
    static class Rules {
        @Bean
        JwtAuthenticationFilter jwtAuthenticationFilter() {
            return new JwtAuthenticationFilter(mock(JwtService.class), mock(CustomUserDetailsService.class));
        }

        @Bean
        OAuth2SuccessHandler oAuth2SuccessHandler() {
            return mock(OAuth2SuccessHandler.class);
        }

        @Bean
        ClientRegistrationRepository clientRegistrationRepository() {
            return mock(ClientRegistrationRepository.class);
        }
    }

    private AnnotationConfigWebApplicationContext context;
    private MockMvc mvc;

    @BeforeEach
    void setUp() {
        context = new AnnotationConfigWebApplicationContext();
        context.register(Rules.class);
        context.setServletContext(new MockServletContext());
        context.refresh();
        mvc = MockMvcBuilders.webAppContextSetup(context).apply(springSecurity()).build();
    }

    @AfterEach
    void tearDown() {
        context.close();
    }

    @ParameterizedTest
    @CsvSource({
            "POST, /api/roadmap/generate",
            "GET,  /api/roadmap/my",
            "GET,  /api/roadmap/all",
            "GET,  /api/enrollments/my",
            "POST, /api/enrollments/courses/1",
            "POST, /api/ai/tutor",
            "GET,  /api/certificates/my"
    })
    void signedOutVisitorsAreRefused(String method, String path) throws Exception {
        int status = mvc.perform(request(HttpMethod.valueOf(method), path)).andReturn().getResponse().getStatus();

        assertThat(status).isEqualTo(401);
    }

    @ParameterizedTest
    @CsvSource({"/api/courses", "/api/careers", "/api/skills", "/api/discovery/questions"})
    void catalogueStaysPublic(String path) throws Exception {
        int status = mvc.perform(request(HttpMethod.GET, path)).andReturn().getResponse().getStatus();

        assertThat(status).isEqualTo(404);
    }

    @ParameterizedTest
    @CsvSource({"POST, /api/courses", "PUT, /api/courses/1"})
    void instructorsCannotUseTheAdminCourseWrites(String method, String path) throws Exception {
        int status = mvc.perform(request(HttpMethod.valueOf(method), path).with(user("i").roles("INSTRUCTOR")))
                .andReturn().getResponse().getStatus();

        assertThat(status).isEqualTo(403);
    }

    @Test
    void errorResponsesKeepTheirStatusInsteadOfBecomingSignedOut() throws Exception {
        // After a 403 or 500 the container re-dispatches to /error without the sign-in filter.
        int status = mvc.perform(request(HttpMethod.GET, "/error").with(r -> {
                    r.setDispatcherType(jakarta.servlet.DispatcherType.ERROR);
                    return r;
                }))
                .andReturn().getResponse().getStatus();

        assertThat(status).isEqualTo(404);
    }

    @Test
    void learnersCanStillPostReviews() throws Exception {
        int status = mvc.perform(request(HttpMethod.POST, "/api/courses/1/reviews").with(user("u").roles("USER")))
                .andReturn().getResponse().getStatus();

        assertThat(status).isEqualTo(404);
    }
}
