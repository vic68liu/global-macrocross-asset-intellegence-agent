package com.macrocross.backend.domain;

import java.math.BigDecimal;
import java.time.LocalDate;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.IdClass;
import jakarta.persistence.Table;

@Entity
@Table(name = "signals")
@IdClass(SignalKey.class)
public class Signal {

	@Id
	@Column(name = "instrument_id")
	private Long instrumentId;

	@Id
	@Column(name = "as_of_date")
	private LocalDate asOfDate;

	@Id
	private String horizon;

	private String regime;

	private BigDecimal score;

	private String label;

	private BigDecimal confidence;

	@Column(name = "risk_level")
	private String riskLevel;

	private String invalidation;

	protected Signal() {
	}

	public Signal(Long instrumentId, LocalDate asOfDate, String horizon, String regime,
			BigDecimal score, String label, BigDecimal confidence, String riskLevel,
			String invalidation) {
		this.instrumentId = instrumentId;
		this.asOfDate = asOfDate;
		this.horizon = horizon;
		this.regime = regime;
		this.score = score;
		this.label = label;
		this.confidence = confidence;
		this.riskLevel = riskLevel;
		this.invalidation = invalidation;
	}

	public Long getInstrumentId() {
		return instrumentId;
	}

	public LocalDate getAsOfDate() {
		return asOfDate;
	}

	public String getHorizon() {
		return horizon;
	}

	public String getRegime() {
		return regime;
	}

	public BigDecimal getScore() {
		return score;
	}

	public String getLabel() {
		return label;
	}

	public BigDecimal getConfidence() {
		return confidence;
	}

	public String getRiskLevel() {
		return riskLevel;
	}

	public String getInvalidation() {
		return invalidation;
	}
}