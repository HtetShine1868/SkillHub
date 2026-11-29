package com.example.backend.roadmap;

import com.example.backend.roadmap.dto.RoadmapResponse;
import com.example.backend.roadmap.dto.RoadmapSummary;
import com.example.backend.user.entity.User;
import com.example.backend.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;

@RestController
@RequestMapping("/api/roadmap")
@RequiredArgsConstructor
public class RoadmapController {

    private final RoadmapService roadmapService;
    private final UserRepository userRepository;

    private User resolveUser(UserDetails principal) {
        if (principal == null || principal.getUsername() == null) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Please sign in.");
        }
        return userRepository.findByEmail(principal.getUsername())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Please sign in."));
    }

    /**
     * POST /api/roadmap/generate
     * Generates the signed-in learner's roadmap for a career, optionally on a chosen track.
     */
    @PostMapping("/generate")
    public ResponseEntity<RoadmapResponse> generateRoadmap(
            @AuthenticationPrincipal UserDetails principal,
            @RequestParam Long careerId,
            @RequestParam(defaultValue = "false") boolean confirm,
            @RequestParam(required = false) String track
    ) {
        User user = resolveUser(principal);
        return ResponseEntity.ok(roadmapService.generateRoadmap(user, careerId, confirm, track));
    }

    @GetMapping("/all")
    public ResponseEntity<List<RoadmapSummary>> listRoadmaps(
            @AuthenticationPrincipal UserDetails principal
    ) {
        return ResponseEntity.ok(roadmapService.listRoadmaps(resolveUser(principal)));
    }

    /** GET /api/roadmap/my — the learner's saved roadmap for a career (empty items if none). */
    @GetMapping("/my")
    public ResponseEntity<RoadmapResponse> getMyRoadmap(
            @AuthenticationPrincipal UserDetails principal,
            @RequestParam Long careerId
    ) {
        return ResponseEntity.ok(roadmapService.getRoadmap(resolveUser(principal), careerId));
    }
}
