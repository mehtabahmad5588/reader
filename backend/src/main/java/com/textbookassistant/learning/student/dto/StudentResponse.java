package com.textbookassistant.learning.student.dto;

import java.util.UUID;

public record StudentResponse(UUID id, String username, String displayName, Integer gradeLevel,
                              String preferredLanguage) {
}