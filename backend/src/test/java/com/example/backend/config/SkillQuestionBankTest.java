package com.example.backend.config;

import com.example.backend.config.SkillQuestionBank.Option;
import com.example.backend.config.SkillQuestionBank.Question;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.stream.Collectors;

import static org.assertj.core.api.Assertions.assertThat;

class SkillQuestionBankTest {

    private final List<Question> bank = SkillQuestionBank.questions();

    @Test
    void everySkillHasOneQuestionAtEachDifficulty() {
        var bySkill = bank.stream().collect(Collectors.groupingBy(Question::skill));
        assertThat(bySkill).hasSize(23);
        bySkill.forEach((skill, questions) ->
                assertThat(questions).as(skill).extracting(Question::difficulty).containsExactlyInAnyOrder(1, 2, 3));
    }

    @Test
    void questionTextsAreUniqueAndOptionsAreDistinct() {
        assertThat(bank).extracting(Question::text).doesNotHaveDuplicates();
        assertThat(bank).allSatisfy(q -> {
            assertThat(q.options()).extracting(Option::key).containsExactly("A", "B", "C", "D");
            assertThat(q.options()).extracting(Option::text).doesNotHaveDuplicates();
            assertThat(q.options()).extracting(Option::key).contains(q.correctKey());
        });
    }

    @Test
    void correctAnswersAreSpreadAcrossAllPositions() {
        var counts = bank.stream().collect(Collectors.groupingBy(Question::correctKey, Collectors.counting()));
        assertThat(counts).containsOnlyKeys("A", "B", "C", "D");
        assertThat(counts.values()).allSatisfy(n -> assertThat(n).isBetween(12L, 23L));
    }
}
