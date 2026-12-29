package com.textbookassistant.learning.user.service;

import java.util.UUID;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.textbookassistant.learning.common.exception.ApiException;
import com.textbookassistant.learning.user.entity.User;
import com.textbookassistant.learning.user.entity.UserStatus;
import com.textbookassistant.learning.user.repository.UserRepository;

@Service
public class UserService {

    private final UserRepository userRepository;

    public UserService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    /** A valid token for a deleted or suspended account is treated as unauthenticated. */
    @Transactional(readOnly = true)
    public User requireActiveUser(UUID publicId) {
        return userRepository.findByPublicId(publicId)
                .filter(user -> user.getStatus() == UserStatus.ACTIVE)
                .orElseThrow(() -> new ApiException(HttpStatus.UNAUTHORIZED, "UNAUTHORIZED",
                        "Account not found or disabled."));
    }
}