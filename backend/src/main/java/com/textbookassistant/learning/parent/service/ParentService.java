package com.textbookassistant.learning.parent.service;

import java.time.Instant;
import java.util.List;
import java.util.UUID;

import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.textbookassistant.learning.audit.AuditService;
import com.textbookassistant.learning.common.exception.ConflictException;
import com.textbookassistant.learning.parent.dto.CreateStudentRequest;
import com.textbookassistant.learning.parent.entity.ParentStudent;
import com.textbookassistant.learning.parent.repository.ParentStudentRepository;
import com.textbookassistant.learning.student.dto.StudentResponse;
import com.textbookassistant.learning.student.entity.StudentProfile;
import com.textbookassistant.learning.student.repository.StudentProfileRepository;
import com.textbookassistant.learning.user.entity.Role;
import com.textbookassistant.learning.user.entity.RoleName;
import com.textbookassistant.learning.user.entity.User;
import com.textbookassistant.learning.user.repository.RoleRepository;
import com.textbookassistant.learning.user.repository.UserRepository;
import com.textbookassistant.learning.user.service.UserService;

@Service
public class ParentService {

    private static final String CONSENT_VERSION = "v1";

    private final UserService userService;
    private final UserRepository userRepository;
    private final RoleRepository roleRepository;
    private final StudentProfileRepository studentProfileRepository;
    private final ParentStudentRepository parentStudentRepository;
    private final PasswordEncoder passwordEncoder;
    private final AuditService auditService;

    public ParentService(UserService userService, UserRepository userRepository, RoleRepository roleRepository,
                         StudentProfileRepository studentProfileRepository, ParentStudentRepository parentStudentRepository,
                         PasswordEncoder passwordEncoder, AuditService auditService) {
        this.userService = userService;
        this.userRepository = userRepository;
        this.roleRepository = roleRepository;
        this.studentProfileRepository = studentProfileRepository;
        this.parentStudentRepository = parentStudentRepository;
        this.passwordEncoder = passwordEncoder;
        this.auditService = auditService;
    }

    @Transactional
    public StudentResponse createStudent(UUID parentPublicId, CreateStudentRequest request, String ipAddress) {
        User parent = userService.requireActiveUser(parentPublicId);

        String username = request.username().trim();
        if (userRepository.existsByUsername(username)) {
            throw new ConflictException("Username is already taken.");
        }

        Role studentRole = roleRepository.findByName(RoleName.STUDENT)
                .orElseThrow(() -> new IllegalStateException("STUDENT role is missing; check the Flyway migrations"));

        User student = new User(username, null, passwordEncoder.encode(request.password()),
                request.displayName().trim());
        student.addRole(studentRole);
        userRepository.save(student);

        StudentProfile profile = studentProfileRepository.save(
                new StudentProfile(student, request.gradeLevel(), request.preferredLanguage()));
        parentStudentRepository.save(new ParentStudent(parent, student, Instant.now(), CONSENT_VERSION));

        auditService.record(parent.getId(), "STUDENT_ACCOUNT_CREATED", "USER",
                student.getPublicId().toString(), ipAddress);

        return new StudentResponse(student.getPublicId(), student.getUsername(), student.getDisplayName(),
                profile.getGradeLevel(), profile.getPreferredLanguage());
    }

    @Transactional(readOnly = true)
    public List<StudentResponse> listStudents(UUID parentPublicId) {
        User parent = userService.requireActiveUser(parentPublicId);
        return parentStudentRepository.findStudentsOfParent(parent.getId());
    }
}