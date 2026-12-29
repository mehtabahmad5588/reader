package com.textbookassistant.learning.user.dto;

import java.util.List;
import java.util.UUID;

import com.textbookassistant.learning.user.entity.User;

public record UserResponse(UUID id, String username, String email, String displayName, List<String> roles) {

    public static UserResponse from(User user) {
        List<String> roleNames = user.getRoles().stream()
                .map(role -> role.getName().name())
                .sorted()
                .toList();
        return new UserResponse(user.getPublicId(), user.getUsername(), user.getEmail(), user.getDisplayName(), roleNames);
    }
}