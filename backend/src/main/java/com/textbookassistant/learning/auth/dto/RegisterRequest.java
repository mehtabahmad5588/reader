package com.textbookassistant.learning.auth.dto;

import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record RegisterRequest(
        @NotBlank @Size(min = 3, max = 50)
        @Pattern(regexp = "^[A-Za-z0-9._-]+$",
                message = "Username may contain letters, digits, dots, underscores and hyphens only")
        String username,

        @NotBlank @Email @Size(max = 255) String email,

        @NotBlank @Size(min = 8, max = 72) String password,

        @NotBlank @Size(max = 100) String displayName) {
}