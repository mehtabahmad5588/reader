package com.textbookassistant.learning.auth.service;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.Instant;
import java.util.Base64;
import java.util.HexFormat;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.textbookassistant.learning.auth.entity.RefreshToken;
import com.textbookassistant.learning.auth.repository.RefreshTokenRepository;
import com.textbookassistant.learning.common.exception.ApiException;
import com.textbookassistant.learning.security.JwtProperties;
import com.textbookassistant.learning.user.entity.User;

@Service
public class RefreshTokenService {

    private final RefreshTokenRepository refreshTokenRepository;
    private final JwtProperties jwtProperties;
    private final SecureRandom secureRandom = new SecureRandom();

    public RefreshTokenService(RefreshTokenRepository refreshTokenRepository, JwtProperties jwtProperties) {
        this.refreshTokenRepository = refreshTokenRepository;
        this.jwtProperties = jwtProperties;
    }

    /** Returns the raw token once; only its SHA-256 hash is stored. */
    @Transactional
    public String issue(User user) {
        byte[] bytes = new byte[32];
        secureRandom.nextBytes(bytes);
        String rawToken = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);

        Instant expiresAt = Instant.now().plus(jwtProperties.refreshTokenTtl());
        refreshTokenRepository.save(new RefreshToken(user, sha256(rawToken), expiresAt));
        return rawToken;
    }

    /** Validates and revokes the presented token (rotation). The caller issues a replacement. */
    @Transactional(noRollbackFor = ApiException.class)
    public RefreshToken consume(String rawToken) {
        RefreshToken token = refreshTokenRepository.findWithUserByTokenHash(sha256(rawToken))
                .orElseThrow(RefreshTokenService::invalidToken);
        Instant now = Instant.now();

        if (token.getRevokedAt() != null) {
            // A rotated token was presented again: assume theft and end every session of this user.
            refreshTokenRepository.revokeAllActiveForUser(token.getUser().getId(), now);
            throw invalidToken();
        }
        if (token.getExpiresAt().isBefore(now)) {
            throw invalidToken();
        }

        token.revoke(now);
        return token;
    }

    @Transactional
    public void revoke(String rawToken) {
        refreshTokenRepository.findWithUserByTokenHash(sha256(rawToken))
                .filter(token -> token.getRevokedAt() == null)
                .ifPresent(token -> token.revoke(Instant.now()));
    }

    private static ApiException invalidToken() {
        return new ApiException(HttpStatus.UNAUTHORIZED, "INVALID_REFRESH_TOKEN",
                "Refresh token is invalid or expired.");
    }

    private static String sha256(String value) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            return HexFormat.of().formatHex(digest.digest(value.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 is not available", e);
        }
    }
}