package com.textbookassistant.learning.parent.entity;

import java.time.Instant;

import com.textbookassistant.learning.user.entity.User;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

@Entity
@Table(name = "parent_students")
public class ParentStudent {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "parent_user_id")
    private User parent;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "student_user_id")
    private User student;

    @Column(name = "consent_given_at")
    private Instant consentGivenAt;

    @Column(name = "consent_version", length = 20)
    private String consentVersion;

    protected ParentStudent() {
    }

    public ParentStudent(User parent, User student, Instant consentGivenAt, String consentVersion) {
        this.parent = parent;
        this.student = student;
        this.consentGivenAt = consentGivenAt;
        this.consentVersion = consentVersion;
    }
}