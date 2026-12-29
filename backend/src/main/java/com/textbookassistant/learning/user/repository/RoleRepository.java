package com.textbookassistant.learning.user.repository;

import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import com.textbookassistant.learning.user.entity.Role;
import com.textbookassistant.learning.user.entity.RoleName;

public interface RoleRepository extends JpaRepository<Role, Long> {

    Optional<Role> findByName(RoleName name);
}