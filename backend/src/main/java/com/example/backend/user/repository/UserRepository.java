package com.example.backend.user.repository;

import com.example.backend.user.entity.AuthProvider;
import com.example.backend.user.entity.Role;
import com.example.backend.user.entity.User;
import jakarta.persistence.LockModeType;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

public interface UserRepository
        extends JpaRepository<User, Long> {
    /** Row lock used to serialise per-user writes; call inside a transaction. */
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select u from User u where u.id = :id")
    Optional<User> lockById(@Param("id") Long id);

    Optional<User> findByEmail(String email);

    List<User> findByRoleIn(Collection<Role> roles);

    Optional<User> findFirstByRoleIn(Collection<Role> roles);

    Optional<User> findByProviderAndProviderId(
            AuthProvider provider,
            String providerId
    );

    boolean existsByEmail(String email);
}