package com.textbookassistant.learning.student.repository;

import org.springframework.data.jpa.repository.JpaRepository;

import com.textbookassistant.learning.student.entity.StudentProfile;

public interface StudentProfileRepository extends JpaRepository<StudentProfile, Long> {
}