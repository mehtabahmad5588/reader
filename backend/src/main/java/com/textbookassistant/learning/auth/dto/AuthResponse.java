package com.textbookassistant.learning.auth.dto;

import com.textbookassistant.learning.user.dto.UserResponse;

public record AuthResponse(String tokenType, String accessToken, long expiresInSeconds, String refreshToken,
                           UserResponse user) {
}