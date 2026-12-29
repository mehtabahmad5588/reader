package com.textbookassistant.learning.student.entity;

import com.textbookassistant.learning.user.entity.User;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.MapsId;
import jakarta.persistence.OneToOne;
import jakarta.persistence.Table;

@Entity
@Table(name = "student_profiles")
public class StudentProfile {

    @Id
    @Column(name = "user_id")
    private Long userId;

    @OneToOne(fetch = FetchType.LAZY, optional = false)
    @MapsId
    @JoinColumn(name = "user_id")
    private User user;

    @Column(name = "grade_level", nullable = false)
    private Integer gradeLevel;

    @Column(name = "preferred_language", nullable = false, length = 10)
    private String preferredLanguage;

    protected StudentProfile() {
    }

    public StudentProfile(User user, Integer gradeLevel, String preferredLanguage) {
        this.user = user;
        this.gradeLevel = gradeLevel;
        this.preferredLanguage = preferredLanguage;
    }

    public User getUser() {
        return user;
    }

    public Integer getGradeLevel() {
        return gradeLevel;
    }

    public String getPreferredLanguage() {
        return preferredLanguage;
    }
}