package com.textbookassistant.learning.parent.dto;

import jakarta.validation.constraints.AssertTrue;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record CreateStudentRequest(
        @NotBlank @Size(min = 3, max = 50)
        @Pattern(regexp = "^[A-Za-z0-9._-]+$",
                message = "Username may contain letters, digits, dots, underscores and hyphens only")
        String username,

        @NotBlank @Size(min = 8, max = 72) String password,

        @NotBlank @Size(max = 100) String displayName,

        @NotNull @Min(1) @Max(12) Integer gradeLevel,

        @NotBlank @Pattern(regexp = "en|ur|ps", message = "Language must be en, ur or ps") String preferredLanguage,

        @AssertTrue(message = "Parental consent is required to create a child account") boolean consentGiven) {
}