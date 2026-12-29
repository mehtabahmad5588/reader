package com.textbookassistant.learning.auth.service;

import java.time.Duration;
import java.time.Instant;
import java.util.concurrent.ConcurrentHashMap;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;

import com.textbookassistant.learning.common.exception.ApiException;

/**
 * In-memory limiter keyed by identifier + IP, so an attacker cannot lock a victim out from another address.
 * It is per application instance; move it to Redis if the backend is ever scaled out.
 */
@Component
public class LoginRateLimiter {

    private static final int MAX_FAILURES = 5;
    private static final Duration WINDOW = Duration.ofMinutes(15);
    private static final int MAX_TRACKED_KEYS = 10_000;

    private record Attempts(int count, Instant windowStart) {
    }

    private final ConcurrentHashMap<String, Attempts> failures = new ConcurrentHashMap<>();

    public void checkAllowed(String key) {
        Attempts current = failures.get(key);
        if (current != null && !isExpired(current, Instant.now()) && current.count() >= MAX_FAILURES) {
            throw new ApiException(HttpStatus.TOO_MANY_REQUESTS, "TOO_MANY_ATTEMPTS",
                    "Too many failed login attempts. Please try again in a few minutes.");
        }
    }

    public void recordFailure(String key) {
        Instant now = Instant.now();
        if (failures.size() > MAX_TRACKED_KEYS) {
            failures.values().removeIf(attempts -> isExpired(attempts, now));
        }
        failures.compute(key, (k, current) -> current == null || isExpired(current, now)
                ? new Attempts(1, now)
                : new Attempts(current.count() + 1, current.windowStart()));
    }

    public void reset(String key) {
        failures.remove(key);
    }

    private static boolean isExpired(Attempts attempts, Instant now) {
        return attempts.windowStart().plus(WINDOW).isBefore(now);
    }
}