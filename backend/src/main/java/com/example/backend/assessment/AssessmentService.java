package com.example.backend.assessment;

import com.example.backend.assessment.dto.*;
import com.example.backend.assessment.dto.AssessmentResultResponse.SkillLevelResult;
import com.example.backend.career.*;
import com.example.backend.skill.*;
import com.example.backend.user.entity.User;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;

@Service
@RequiredArgsConstructor
@Slf4j
public class AssessmentService {

    private final AssessmentQuestionRepository questionRepository;
    private final AssessmentAttemptRepository attemptRepository;
    private final CareerRepository careerRepository;
    private final CareerSkillRepository careerSkillRepository;
    private final UserSkillRepository userSkillRepository;
    private final SkillRepository skillRepository;
    private final ObjectMapper objectMapper;

    private static final int SKILLS_PER_CHECK = 5;
    private static final int KNOWLEDGE_PER_SKILL = 3;

    /**
     * Builds a career-specific skill test for the most important required skills:
     * a self-rating, then knowledge questions from easy to hard, so recommendations
     * and roadmaps reflect measured ability instead of only self-report.
     */
    public List<AssessmentQuestionResponse> getQuestionsForCareer(Long careerId) {
        List<CareerSkill> requiredSkills = new ArrayList<>(careerSkillRepository.findByCareerId(careerId));
        requiredSkills.sort(byImportance());

        List<AssessmentQuestionResponse> questions = new ArrayList<>();
        Set<Long> usedIds = new HashSet<>();
        int skillsCovered = 0;

        for (CareerSkill cs : requiredSkills) {
            if (skillsCovered >= SKILLS_PER_CHECK) {
                break;
            }
            if (cs.getSkill() == null) {
                continue;
            }

            List<AssessmentQuestion> skillQs = questionRepository.findBySkillId(cs.getSkill().getId());
            AssessmentQuestion self = skillQs.stream()
                    .filter(q -> isExperienceQuestion(q.getType()))
                    .min(byOrder())
                    .orElse(null);

            List<AssessmentQuestion> knowledge = pickAcrossDifficulties(skillQs.stream()
                    .filter(q -> !isExperienceQuestion(q.getType()))
                    .sorted(byOrder())
                    .toList());

            boolean added = false;
            if (self != null && usedIds.add(self.getId())) {
                questions.add(toResponse(self));
                added = true;
            }
            for (AssessmentQuestion kq : knowledge) {
                if (usedIds.add(kq.getId())) {
                    questions.add(toResponse(kq));
                    added = true;
                }
            }
            if (added) {
                skillsCovered++;
            }
        }

        return questions;
    }

    /** One question per difficulty where possible, topped up with others, easiest first. */
    private static List<AssessmentQuestion> pickAcrossDifficulties(List<AssessmentQuestion> ordered) {
        Map<Integer, AssessmentQuestion> onePerDifficulty = new LinkedHashMap<>();
        ordered.forEach(q -> onePerDifficulty.putIfAbsent(difficultyOf(q), q));

        List<AssessmentQuestion> picked = new ArrayList<>(onePerDifficulty.values().stream()
                .limit(KNOWLEDGE_PER_SKILL)
                .toList());
        for (AssessmentQuestion q : ordered) {
            if (picked.size() >= KNOWLEDGE_PER_SKILL) break;
            if (!picked.contains(q)) picked.add(q);
        }
        picked.sort(Comparator.comparingInt(AssessmentService::difficultyOf));
        return picked;
    }

    private static int difficultyOf(AssessmentQuestion q) {
        return q.getDifficulty() != null ? q.getDifficulty() : 1;
    }

    private static Comparator<CareerSkill> byImportance() {
        return Comparator
                .comparingDouble((CareerSkill cs) -> cs.getImportance() != null ? cs.getImportance() : 0.0)
                .reversed()
                .thenComparing(cs -> cs.getSkill() == null ? Long.MAX_VALUE : cs.getSkill().getId());
    }

    private static Comparator<AssessmentQuestion> byOrder() {
        return Comparator
                .comparing(AssessmentQuestion::getOrderIndex, Comparator.nullsLast(Integer::compareTo))
                .thenComparing(AssessmentQuestion::getId, Comparator.nullsLast(Long::compareTo));
    }

    private boolean isExperienceQuestion(String type) {
        if (type == null) {
            return false;
        }
        return "SELF_REPORTED".equalsIgnoreCase(type)
                || "skill-level".equalsIgnoreCase(type)
                || "experience".equalsIgnoreCase(type);
    }

    /**
     * Submits and grades the assessment.
     * Updates/creates UserSkill records using the spec §14 & §15 formula.
     */
    @Transactional
    public AssessmentResultResponse submitAssessment(User user, AssessmentSubmitRequest request) {
        if (request == null || request.careerId() == null) {
            throw new IllegalArgumentException("careerId is required");
        }

        Career career = careerRepository.findById(request.careerId())
                .orElseThrow(() -> new IllegalArgumentException("Career not found"));

        Map<Long, CareerSkill> careerSkillsBySkill = new LinkedHashMap<>();
        for (CareerSkill cs : careerSkillRepository.findByCareerId(career.getId())) {
            if (cs.getSkill() == null) {
                continue;
            }
            careerSkillsBySkill.putIfAbsent(cs.getSkill().getId(), cs);
        }
        List<CareerSkill> careerSkills = new ArrayList<>(careerSkillsBySkill.values());
        careerSkills.sort(byImportance());
        Set<Long> relevantSkillIds = careerSkillsBySkill.keySet();

        // Fetch all questions answered by user
        List<AssessmentQuestion> allQuestions = questionRepository.findAll();
        Map<Long, AssessmentQuestion> questionMap = new HashMap<>();
        for (AssessmentQuestion q : allQuestions) {
            questionMap.put(q.getId(), q);
        }

        // Group answers by Skill
        Map<Long, List<GradedAnswer>> skillAnswers = new HashMap<>();

        Map<Long, String> submittedAnswers = normalizeAnswers(request.answers());
        submittedAnswers.forEach((questionId, answerValue) -> {
            AssessmentQuestion question = questionMap.get(questionId);
            if (question == null || question.getSkill() == null || answerValue == null) return;

            Long skillId = question.getSkill().getId();
            if (!relevantSkillIds.contains(skillId)) return;

            skillAnswers.computeIfAbsent(skillId, k -> new ArrayList<>())
                    .add(new GradedAnswer(question, answerValue));
        });

        Map<Long, UserSkill> storedSkills = new HashMap<>();
        for (UserSkill stored : userSkillRepository.findByUserId(user.getId())) {
            storedSkills.put(stored.getSkill().getId(), stored);
        }

        List<SkillLevelResult> results = new ArrayList<>();
        List<Integer> measuredLevels = new ArrayList<>();
        double totalKnowledgeQuestions = 0;
        double totalCorrectKnowledgeQuestions = 0;

        for (CareerSkill cs : careerSkills) {
            Skill skill = cs.getSkill();
            List<GradedAnswer> answers = skillAnswers.getOrDefault(skill.getId(), List.of());

            Double selfReportedLevel = null;
            double weightedCorrect = 0;
            double weightedTotal = 0;

            for (GradedAnswer ga : answers) {
                AssessmentQuestion q = ga.question;
                String ans = ga.answerValue;

                if ("SELF_REPORTED".equalsIgnoreCase(q.getType()) || "skill-level".equalsIgnoreCase(q.getType()) || "experience".equalsIgnoreCase(q.getType())) {
                    try {
                        selfReportedLevel = Double.parseDouble(ans);
                    } catch (NumberFormatException e) {
                        // Ignore invalid self-reported level
                    }
                } else {
                    // Knowledge / Practical question
                    int diff = q.getDifficulty() != null ? q.getDifficulty() : 1;
                    weightedTotal += diff;
                    totalKnowledgeQuestions += diff;

                    if (q.getCorrectAnswer() != null && q.getCorrectAnswer().equalsIgnoreCase(ans.trim())) {
                        weightedCorrect += diff;
                        totalCorrectKnowledgeQuestions += diff;
                    }
                }
            }

            // Calculate assessment level (spec §14)
            Integer assessmentLevel = null;
            if (weightedTotal > 0) {
                double pct = (weightedCorrect / weightedTotal) * 100.0;
                assessmentLevel = convertScoreToLevel(pct);
                // Answering something correctly is never "no knowledge", even if it was only the easy one.
                if (weightedCorrect > 0) {
                    assessmentLevel = Math.max(1, assessmentLevel);
                }
            }

            // Calculate final skill level (spec §15)
            int finalLevel = 0;
            String source = "Assessment";
            double confidence = 0.5;

            if (assessmentLevel != null && selfReportedLevel != null) {
                double calculated = (assessmentLevel * 0.75) + (selfReportedLevel * 0.25);
                finalLevel = (int) Math.round(calculated);
                confidence = 0.8;
            } else if (assessmentLevel != null) {
                finalLevel = assessmentLevel;
                confidence = 0.7;
            } else if (selfReportedLevel != null) {
                finalLevel = selfReportedLevel.intValue();
                source = "Self-Reported";
                confidence = 0.3;
            }

            // Clamp final level between 0 and 5
            finalLevel = Math.max(0, Math.min(5, finalLevel));

            // A skill with no usable answer was not measured here: keep what we already know.
            if (assessmentLevel == null && selfReportedLevel == null) {
                UserSkill stored = storedSkills.get(skill.getId());
                if (stored != null) {
                    results.add(new SkillLevelResult(
                            skill.getId(),
                            skill.getName(),
                            stored.getCurrentLevel(),
                            stored.getSource(),
                            stored.getConfidence()
                    ));
                }
                continue;
            }
            measuredLevels.add(finalLevel);

            // Save user skill profile
            saveOrUpdateUserSkill(user, skill, finalLevel, confidence, source);

            results.add(new SkillLevelResult(
                    skill.getId(),
                    skill.getName(),
                    finalLevel,
                    source,
                    confidence
            ));
        }

        // Overall score calculation
        double overallScore = totalKnowledgeQuestions > 0 
                ? (totalCorrectKnowledgeQuestions / totalKnowledgeQuestions) * 100.0 
                : measuredLevels.stream().mapToInt(Integer::intValue).average().orElse(0) * 20.0;

        // Store attempt history
        String detailsJson = "";
        try {
            detailsJson = objectMapper.writeValueAsString(results);
        } catch (Exception e) {
            log.error("Failed to serialize assessment details JSON", e);
        }

        AssessmentAttempt attempt = AssessmentAttempt.builder()
                .user(user)
                .career(career)
                .score(overallScore)
                .detailsJson(detailsJson)
                .build();

        attemptRepository.save(attempt);

        return new AssessmentResultResponse(
                attempt.getId(),
                career.getId(),
                overallScore,
                results
        );
    }

    private int convertScoreToLevel(double scorePercentage) {
        // Spec §14 thresholds
        if (scorePercentage < 20.0) return 0;
        if (scorePercentage < 40.0) return 1;
        if (scorePercentage < 60.0) return 2;
        if (scorePercentage < 75.0) return 3;
        if (scorePercentage < 90.0) return 4;
        return 5;
    }

    private Map<Long, String> normalizeAnswers(Map<?, ?> rawAnswers) {
        Map<Long, String> normalized = new HashMap<>();
        if (rawAnswers == null) {
            return normalized;
        }
        rawAnswers.forEach((key, value) -> {
            if (key == null || value == null) {
                return;
            }
            try {
                normalized.put(Long.valueOf(key.toString()), value.toString());
            } catch (NumberFormatException ignored) {
                // skip malformed question ids
            }
        });
        return normalized;
    }

    private void saveOrUpdateUserSkill(User user, Skill skill, int level, double confidence, String source) {
        userSkillRepository.upsertUserSkill(
                user.getId(),
                skill.getId(),
                level,
                confidence,
                source
        );
    }

    private AssessmentQuestionResponse toResponse(AssessmentQuestion q) {
        return new AssessmentQuestionResponse(
                q.getId(),
                q.getSkill() != null ? q.getSkill().getId() : null,
                q.getSkill() != null ? q.getSkill().getName() : null,
                q.getQuestion(),
                q.getType(),
                q.getOptionsJson(),
                q.getDifficulty()
        );
    }

    private static class GradedAnswer {
        final AssessmentQuestion question;
        final String answerValue;

        GradedAnswer(AssessmentQuestion question, String answerValue) {
            this.question = question;
            this.answerValue = answerValue;
        }
    }
}
