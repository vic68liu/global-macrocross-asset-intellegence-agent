package com.macrocross.backend.domain;

import java.math.BigDecimal;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "factor_config")
public class FactorConfig {

	@Id
	private String name;

	@Column(nullable = false)
	private BigDecimal weight;

	@Column(nullable = false)
	private boolean enabled = true;

	protected FactorConfig() {
	}

	public FactorConfig(String name, BigDecimal weight, boolean enabled) {
		this.name = name;
		this.weight = weight;
		this.enabled = enabled;
	}

	public String getName() {
		return name;
	}

	public BigDecimal getWeight() {
		return weight;
	}

	public boolean isEnabled() {
		return enabled;
	}

	public void setWeight(BigDecimal weight) {
		this.weight = weight;
	}

	public void setEnabled(boolean enabled) {
		this.enabled = enabled;
	}
}