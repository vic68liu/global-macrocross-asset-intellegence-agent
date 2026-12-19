package com.macrocross.backend.repo;

import org.springframework.data.jpa.repository.JpaRepository;

import com.macrocross.backend.domain.FactorConfig;

public interface FactorConfigRepository extends JpaRepository<FactorConfig, String> {
}