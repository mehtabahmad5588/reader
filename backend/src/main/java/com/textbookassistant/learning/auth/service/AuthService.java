package com.textbookassistant.learning.auth.service;

import java.util.Locale;

import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.textbookassistant.learning.audit.AuditService;
import com.textbookassistant.learning.auth.dto.AuthResponse;
import com.textbookassistant.learning.auth.dto.LoginRequest;
import com.textbookassistant.learning.auth.dto.RefreshRequest;
import com.textbookassistant.learning.auth.dto.RegisterRequest;
import com.textbookassistant.learning.auth.entity.RefreshToken;
import com.textbookassistant.learning.common.exception.ApiException;
import com.textbookassistant.learning.common.exception.ConflictException;
import com.textbookassistant.learning.security.JwtService;
import com.textbookassistant.learning.user.dto.UserResponse;
import com.textbookassistant.learning.user.entity.Role;
import com.textbookassistant.learning.user.entity.RoleName;
import com.textbookassistant.learning.user.entity.User;
import com.textbookassistant.learning.user.entity.UserStatus;
import com.textbookassistant.learning.user.repository.RoleRepository;
import com.textbookassistant.learning.user.repository.UserRepository;

@Service
public class AuthService {

    private final UserRepository userRepository;
    private final RoleRepository roleRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtService jwtService;
    private final RefreshTokenService refreshTokenService;
    private final LoginRateLimiter loginRateLimiter;
    private final AuditService auditService;
    private final String dummyPasswordHash;

    public AuthService(UserRepository userRepository, RoleRepository roleRepository, PasswordEncoder passwordEncoder,
                       JwtService jwtService, RefreshTokenService refreshTokenService, LoginRateLimiter loginRateLimiter,
                       AuditService auditService) {
        this.userRepository = userRepository;
        this.roleRepository = roleRepository;
        this.passwordEncoder = passwordEncoder;
        this.jwtService = jwtService;
        this.refreshTokenService = refreshTokenService;
        this.loginRateLimiter = loginRateLimiter;
        this.auditService = auditService;
        // Compared against when the account does not exist, so response time does not reveal which accounts exist.
        this.dummyPasswordHash = passwordEncoder.encode("not-a-real-password");
    }

    @Transactional
    public AuthResponse registerParent(RegisterRequest request, String ipAddress) {
        String username = request.username().trim();
        String email = request.email().trim().toLowerCase(Locale.ROOT);

        if (userRepository.existsByUsername(username)) {
            throw new ConflictException("Username is already taken.");
        }
        if (userRepository.existsByEmail(email)) {
            throw new ConflictException("An account with this email already exists.");
        }

        Role parentRole = roleRepository.findByName(RoleName.PARENT)
                .orElseThrow(() -> new IllegalStateException("PARENT role is missing; check the Flyway migrations"));

        User user = new User(username, email, passwordEncoder.encode(request.password()),
                request.displayName().trim());
        user.addRole(parentRole);
        userRepository.save(user);

        auditService.record(user.getId(), "USER_REGISTERED", "USER", user.getPublicId().toString(), ipAddress);
        return issueTokens(user);
    }

    @Transactional(noRollbackFor = ApiException.class)
    public AuthResponse login(LoginRequest request, String ipAddress) {
        String identifier = request.identifier().trim();
        String limiterKey = identifier.toLowerCase(Locale.ROOT) + "|" + ipAddress;
        loginRateLimiter.checkAllowed(limiterKey);

        User user = userRepository.findByUsernameOrEmail(identifier, identifier).orElse(null);
        String hashToCheck = user != null ? user.getPasswordHash() : dummyPasswordHash;
        boolean passwordMatches = passwordEncoder.matches(request.password(), hashToCheck);

        if (user == null || !passwordMatches || user.getStatus() != UserStatus.ACTIVE) {
            loginRateLimiter.recordFailure(limiterKey);
            auditService.record(user != null ? user.getId() : null, "LOGIN_FAILED", "USER", null, ipAddress);
            throw new ApiException(HttpStatus.UNAUTHORIZED, "INVALID_CREDENTIALS", "Invalid username or password.");
        }

        loginRateLimiter.reset(limiterKey);
        auditService.record(user.getId(), "LOGIN_SUCCEEDED", "USER", user.getPublicId().toString(), ipAddress);
        return issueTokens(user);
    }

    @Transactional(noRollbackFor = ApiException.class)
    public AuthResponse refresh(RefreshRequest request) {
        RefreshToken used = refreshTokenService.consume(request.refreshToken());
        User user = used.getUser();
        if (user.getStatus() != UserStatus.ACTIVE) {
            throw new ApiException(HttpStatus.UNAUTHORIZED, "INVALID_REFRESH_TOKEN",
                    "Refresh token is invalid or expired.");
        }
        return issueTokens(user);
    }

    @Transactional
    public void logout(RefreshRequest request) {
        refreshTokenService.revoke(request.refreshToken());
    }

    private AuthResponse issueTokens(User user) {
        String accessToken = jwtService.createAccessToken(user);
        String refreshToken = refreshTokenService.issue(user);
        return new AuthResponse("Bearer", accessToken, jwtService.accessTokenTtlSeconds(), refreshToken,
                UserResponse.from(user));
    }
}