package com.example.backend.assessment;

import com.example.backend.assessment.dto.AssessmentQuestionResponse;
import com.example.backend.assessment.dto.AssessmentResultResponse;
import com.example.backend.assessment.dto.AssessmentSubmitRequest;
import com.example.backend.career.Career;
import com.example.backend.career.CareerRepository;
import com.example.backend.career.CareerSkill;
import com.example.backend.career.CareerSkillRepository;
import com.example.backend.skill.Skill;
import com.example.backend.skill.SkillRepository;
import com.example.backend.skill.UserSkill;
import com.example.backend.skill.UserSkillRepository;
import com.example.backend.user.entity.User;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Map;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

class AssessmentServiceTest {

    private final AssessmentQuestionRepository questions = mock(AssessmentQuestionRepository.class);
    private final AssessmentAttemptRepository attempts = mock(AssessmentAttemptRepository.class);
    private final CareerRepository careers = mock(CareerRepository.class);
    private final CareerSkillRepository careerSkills = mock(CareerSkillRepository.class);
    private final UserSkillRepository userSkills = mock(UserSkillRepository.class);
    private final AssessmentService service = new AssessmentService(
            questions, attempts, careers, careerSkills, userSkills, mock(SkillRepository.class), new ObjectMapper());

    private final User user = User.builder().id(7L).build();
    private final Skill java = Skill.builder().id(1L).name("Java").build();
    private final Skill docker = Skill.builder().id(2L).name("Docker").build();
    private final Skill redis = Skill.builder().id(3L).name("Redis").build();

    @BeforeEach
    void setUp() {
        Career career = Career.builder().id(1L).name("Backend Developer").build();
        when(careers.findById(1L)).thenReturn(Optional.of(career));
        when(careerSkills.findByCareerId(1L)).thenReturn(List.of(
                CareerSkill.builder().career(career).skill(java).requiredLevel(4).importance(0.9).build(),
                CareerSkill.builder().career(career).skill(docker).requiredLevel(2).importance(0.6).build(),
                CareerSkill.builder().career(career).skill(redis).requiredLevel(2).importance(0.5).build()
        ));
        when(questions.findAll()).thenReturn(List.of(
                AssessmentQuestion.builder().id(100L).skill(java).type("SELF_REPORTED").difficulty(1).build()
        ));
        // Docker was measured earlier, on another career's skill check.
        when(userSkills.findByUserId(7L)).thenReturn(List.of(
                UserSkill.builder().skill(docker).currentLevel(4).confidence(0.8).source("Assessment").build()
        ));
    }

    @Test
    void skillsThatWereNotAskedKeepTheirStoredLevel() {
        service.submitAssessment(user, new AssessmentSubmitRequest(1L, Map.of("100", "3")));

        verify(userSkills).upsertUserSkill(7L, 1L, 3, 0.3, "Self-Reported");
        verify(userSkills, never()).upsertUserSkill(anyLong(), eq(2L), anyInt(), anyDouble(), anyString());
        verify(userSkills, never()).upsertUserSkill(anyLong(), eq(3L), anyInt(), anyDouble(), anyString());
    }

    @Test
    void resultsShowAskedAndPreviouslyMeasuredSkillsOnly() {
        AssessmentResultResponse result =
                service.submitAssessment(user, new AssessmentSubmitRequest(1L, Map.of("100", "3")));

        assertThat(result.skillResults())
                .extracting(AssessmentResultResponse.SkillLevelResult::skillName,
                        AssessmentResultResponse.SkillLevelResult::level)
                .containsExactly(
                        org.assertj.core.groups.Tuple.tuple("Java", 3),
                        org.assertj.core.groups.Tuple.tuple("Docker", 4));
    }

    @Test
    void scoreWithoutKnowledgeQuestionsReflectsSelfRating() {
        AssessmentResultResponse result =
                service.submitAssessment(user, new AssessmentSubmitRequest(1L, Map.of("100", "2")));

        assertThat(result.overallScore()).isEqualTo(40.0);
    }

    private static AssessmentQuestion knowledge(long id, Skill skill, int difficulty, int order) {
        return AssessmentQuestion.builder().id(id).skill(skill).type("KNOWLEDGE")
                .difficulty(difficulty).orderIndex(order).correctAnswer("A").build();
    }

    @Test
    void eachSkillGetsASelfRatingThenOneQuestionPerDifficulty() {
        when(questions.findBySkillId(1L)).thenReturn(List.of(
                knowledge(1, java, 1, 5), knowledge(2, java, 1, 0), knowledge(3, java, 2, 6),
                knowledge(4, java, 3, 0), knowledge(5, java, 2, 0),
                AssessmentQuestion.builder().id(9L).skill(java).type("SELF_REPORTED").orderIndex(1).build()));

        assertThat(service.getQuestionsForCareer(1L))
                .extracting(AssessmentQuestionResponse::id)
                .containsExactly(9L, 2L, 5L, 4L);
    }

    @Test
    void missingDifficultiesAreFilledWithOtherQuestions() {
        when(questions.findBySkillId(1L)).thenReturn(List.of(
                knowledge(1, java, 1, 1), knowledge(2, java, 1, 2), knowledge(3, java, 1, 3), knowledge(4, java, 1, 4)));

        assertThat(service.getQuestionsForCareer(1L))
                .extracting(AssessmentQuestionResponse::id)
                .containsExactly(1L, 2L, 3L);
    }

    /** Levels for a Java answer set: "A" is right, anything else (including SKIP) is wrong. */
    private int javaLevel(String self, String easy, String medium, String hard) {
        when(questions.findAll()).thenReturn(List.of(
                AssessmentQuestion.builder().id(100L).skill(java).type("SELF_REPORTED").build(),
                knowledge(1, java, 1, 1), knowledge(2, java, 2, 2), knowledge(3, java, 3, 3)));
        return service.submitAssessment(user, new AssessmentSubmitRequest(1L,
                        Map.of("100", self, "1", easy, "2", medium, "3", hard)))
                .skillResults().get(0).level();
    }

    @Test
    void levelsFollowWhatTheLearnerCanAnswer() {
        assertThat(javaLevel("0", "SKIP", "SKIP", "SKIP")).isZero();
        assertThat(javaLevel("1", "A", "SKIP", "SKIP")).isEqualTo(1);
        assertThat(javaLevel("2", "A", "A", "SKIP")).isEqualTo(2);
        assertThat(javaLevel("3", "A", "SKIP", "A")).isEqualTo(3);
        assertThat(javaLevel("4", "A", "A", "A")).isEqualTo(5);
        assertThat(javaLevel("4", "SKIP", "SKIP", "SKIP")).isEqualTo(1);
    }

    @Test
    void scoreIsZeroWhenNothingWasAnswered() {
        AssessmentResultResponse result =
                service.submitAssessment(user, new AssessmentSubmitRequest(1L, Map.of()));

        assertThat(result.overallScore()).isZero();
    }
}
