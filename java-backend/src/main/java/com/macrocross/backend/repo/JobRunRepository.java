package com.macrocross.backend.repo;

import org.springframework.data.jpa.repository.JpaRepository;

import com.macrocross.backend.domain.JobRun;

public interface JobRunRepository extends JpaRepository<JobRun, Long> {
}