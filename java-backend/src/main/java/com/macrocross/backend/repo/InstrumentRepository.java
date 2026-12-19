package com.macrocross.backend.repo;

import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import com.macrocross.backend.domain.Instrument;

public interface InstrumentRepository extends JpaRepository<Instrument, Long> {

	Optional<Instrument> findByCode(String code);
}