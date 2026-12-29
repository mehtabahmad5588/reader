package com.textbookassistant.learning.parent.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import com.textbookassistant.learning.parent.entity.ParentStudent;
import com.textbookassistant.learning.student.dto.StudentResponse;

public interface ParentStudentRepository extends JpaRepository<ParentStudent, Long> {

    @Query("""
            select new com.textbookassistant.learning.student.dto.StudentResponse(
                s.publicId, s.username, s.displayName, sp.gradeLevel, sp.preferredLanguage)
            from ParentStudent ps
            join ps.student s
            join StudentProfile sp on sp.user.id = s.id
            where ps.parent.id = :parentId
            order by s.displayName
            """)
    List<StudentResponse> findStudentsOfParent(@Param("parentId") Long parentId);
}