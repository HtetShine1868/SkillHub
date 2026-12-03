package com.example.backend.config;

import com.example.backend.career.*;
import com.example.backend.career.dto.DiscoveryMatchRequest;
import com.example.backend.career.dto.DiscoveryMatchResponse.CareerMatchResult;
import com.example.backend.config.DiscoveryQuestionBank.Option;
import com.example.backend.config.DiscoveryQuestionBank.Path;
import com.example.backend.config.DiscoveryQuestionBank.Question;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;

import java.util.*;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.*;

/** Runs simulated people through the real scoring service to check the results are accurate. */
class DiscoveryQuestionBankTest {

    private static final int TRIALS = 2000;

    private final List<Question> bank = DiscoveryQuestionBank.questions();
    private final CareerDiscoveryService service = serviceFor(bank);

    private static long careerId(Path path) {
        return path.ordinal() + 1L;
    }

    private static CareerDiscoveryService serviceFor(List<Question> bank) {
        ObjectMapper mapper = new ObjectMapper();
        List<CareerDiscoveryQuestion> stored = new ArrayList<>();
        for (int i = 0; i < bank.size(); i++) {
            stored.add(CareerDiscoveryQuestion.builder()
                    .id(i + 1L)
                    .question(bank.get(i).text())
                    .orderIndex(i + 1)
                    .optionsJson(DataInitializer.discoveryOptionsJson(mapper, bank.get(i), DiscoveryQuestionBankTest::careerId))
                    .build());
        }
        CareerDiscoveryQuestionRepository questions = mock(CareerDiscoveryQuestionRepository.class);
        when(questions.findAllByOrderByOrderIndexAsc()).thenReturn(stored);
        CareerRepository careers = mock(CareerRepository.class);
        when(careers.findAll()).thenReturn(Arrays.stream(Path.values())
                .map(p -> Career.builder().id(careerId(p)).name(p.careerName()).build())
                .toList());
        return new CareerDiscoveryService(questions, careers, mapper);
    }

    /** The option a person leaning towards this career would pick: most points for it, then least for others. */
    private static int bestOption(Question question, Path path) {
        int best = 0;
        double bestScore = -Double.MAX_VALUE;
        for (int i = 0; i < question.options().size(); i++) {
            Option option = question.options().get(i);
            int own = option.weights().getOrDefault(path, 0);
            int others = option.weights().values().stream().mapToInt(Integer::intValue).sum() - own;
            double score = own * 100 - others;
            if (score > bestScore) {
                bestScore = score;
                best = i;
            }
        }
        return best;
    }

    private List<CareerMatchResult> match(Map<Long, Integer> answers) {
        return service.calculateMatches(new DiscoveryMatchRequest(answers)).topCareers();
    }

    private Map<Long, Integer> persona(Path path, double followChance, Random random) {
        Map<Long, Integer> answers = new HashMap<>();
        for (int i = 0; i < bank.size(); i++) {
            Question question = bank.get(i);
            answers.put(i + 1L, random.nextDouble() < followChance
                    ? bestOption(question, path)
                    : random.nextInt(question.options().size()));
        }
        return answers;
    }

    @Test
    void consistentAnswersPutThatCareerFirst() {
        for (Path path : Path.values()) {
            List<CareerMatchResult> top = match(persona(path, 1.0, new Random(1)));
            assertThat(top.get(0).careerName()).as(path.careerName()).isEqualTo(path.careerName());
            assertThat(top.get(0).matchPercentage() - top.get(1).matchPercentage())
                    .as("lead for " + path.careerName() + " over " + top.get(1).careerName())
                    .isGreaterThanOrEqualTo(10.0);
        }
    }

    @Test
    void mostlyConsistentAnswersKeepThatCareerInTheTopThree() {
        Random random = new Random(42);
        for (Path path : Path.values()) {
            int hits = 0;
            for (int trial = 0; trial < TRIALS; trial++) {
                if (match(persona(path, 0.65, random)).stream().limit(3)
                        .anyMatch(r -> r.careerName().equals(path.careerName()))) {
                    hits++;
                }
            }
            assertThat(hits / (double) TRIALS).as(path.careerName()).isGreaterThanOrEqualTo(0.9);
        }
    }

    @Test
    void randomAnswersDoNotFavourOneCareer() {
        Random random = new Random(7);
        Map<String, Integer> wins = new HashMap<>();
        int trials = TRIALS * 10;
        for (int trial = 0; trial < trials; trial++) {
            wins.merge(match(persona(Path.BACKEND, 0.0, random)).get(0).careerName(), 1, Integer::sum);
        }
        for (Path path : Path.values()) {
            // An even split is 8.3% each.
            assertThat(wins.getOrDefault(path.careerName(), 0) / (double) trials)
                    .as(path.careerName() + " in " + wins)
                    .isBetween(0.04, 0.14);
        }
    }

    @Test
    void everyQuestionHasASectionAndAFewShortOptions() {
        assertThat(bank).hasSizeBetween(15, 20);
        for (Question question : bank) {
            assertThat(question.section()).isNotBlank();
            assertThat(question.options()).hasSizeBetween(4, 5);
            assertThat(question.options()).allSatisfy(o -> {
                assertThat(o.label().length()).isLessThanOrEqualTo(70);
                assertThat(o.weights()).isNotEmpty();
                assertThat(o.weights().values()).allSatisfy(w -> assertThat(w).isBetween(1, 5));
            });
        }
    }
}
