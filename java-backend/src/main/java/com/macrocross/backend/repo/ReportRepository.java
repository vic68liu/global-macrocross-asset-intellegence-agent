package com.macrocross.backend.repo;

import org.springframework.data.jpa.repository.JpaRepository;

import com.macrocross.backend.domain.Report;

public interface ReportRepository extends JpaRepository<Report, Long> {
}