package com.textbookassistant.learning.student.service;

import java.util.UUID;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.textbookassistant.learning.common.exception.ResourceNotFoundException;
import com.textbookassistant.learning.student.dto.StudentResponse;
import com.textbookassistant.learning.student.entity.StudentProfile;
import com.textbookassistant.learning.student.repository.StudentProfileRepository;
import com.textbookassistant.learning.user.entity.User;
import com.textbookassistant.learning.user.service.UserService;

@Service
public class StudentService {

    private final UserService userService;
    private final StudentProfileRepository studentProfileRepository;

    public StudentService(UserService userService, StudentProfileRepository studentProfileRepository) {
        this.userService = userService;
        this.studentProfileRepository = studentProfileRepository;
    }

    @Transactional(readOnly = true)
    public StudentResponse getOwnProfile(UUID studentPublicId) {
        User user = userService.requireActiveUser(studentPublicId);
        StudentProfile profile = studentProfileRepository.findById(user.getId())
                .orElseThrow(() -> new ResourceNotFoundException("Student profile not found."));
        return new StudentResponse(user.getPublicId(), user.getUsername(), user.getDisplayName(),
                profile.getGradeLevel(), profile.getPreferredLanguage());
    }
}