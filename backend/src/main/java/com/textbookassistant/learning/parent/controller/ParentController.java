package com.textbookassistant.learning.parent.controller;

import java.util.List;
import java.util.UUID;

import org.springframework.http.HttpStatus;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import com.textbookassistant.learning.parent.dto.CreateStudentRequest;
import com.textbookassistant.learning.parent.service.ParentService;
import com.textbookassistant.learning.student.dto.StudentResponse;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;

@RestController
@RequestMapping("/api/v1/parents/me/students")
@PreAuthorize("hasRole('PARENT')")
public class ParentController {

    private final ParentService parentService;

    public ParentController(ParentService parentService) {
        this.parentService = parentService;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public StudentResponse createStudent(@AuthenticationPrincipal Jwt jwt,
                                         @Valid @RequestBody CreateStudentRequest request, HttpServletRequest http) {
        return parentService.createStudent(UUID.fromString(jwt.getSubject()), request, http.getRemoteAddr());
    }

    @GetMapping
    public List<StudentResponse> listStudents(@AuthenticationPrincipal Jwt jwt) {
        return parentService.listStudents(UUID.fromString(jwt.getSubject()));
    }
}