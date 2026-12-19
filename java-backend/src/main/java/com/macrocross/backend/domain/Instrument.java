package com.macrocross.backend.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "instruments")
public class Instrument {

	@Id
	@GeneratedValue(strategy = GenerationType.IDENTITY)
	private Long id;

	@Column(nullable = false)
	private String code;

	@Column(nullable = false)
	private String name;

	@Column(nullable = false)
	private String market = "CN";

	@Column(name = "type", nullable = false)
	private String type;

	@Column(nullable = false)
	private boolean enabled = true;

	protected Instrument() {
	}

	public Instrument(String code, String name, String type) {
		this.code = code;
		this.name = name;
		this.type = type;
	}

	public Long getId() {
		return id;
	}

	public String getCode() {
		return code;
	}

	public String getName() {
		return name;
	}

	public String getMarket() {
		return market;
	}

	public String getType() {
		return type;
	}

	public boolean isEnabled() {
		return enabled;
	}
}