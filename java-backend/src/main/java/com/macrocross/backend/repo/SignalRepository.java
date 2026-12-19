package com.macrocross.backend.repo;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;

import com.macrocross.backend.domain.Signal;
import com.macrocross.backend.domain.SignalKey;

public interface SignalRepository extends JpaRepository<Signal, SignalKey> {

	List<Signal> findByHorizon(String horizon);
}