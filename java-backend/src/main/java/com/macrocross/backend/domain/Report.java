package com.macrocross.backend.domain;

import java.time.LocalDate;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "reports")
public class Report {

	@Id
	@GeneratedValue(strategy = GenerationType.IDENTITY)
	private Long id;

	@Column(name = "instrument_id")
	private Long instrumentId;

	@Column(name = "as_of_date", nullable = false)
	private LocalDate asOfDate;

	@Column(name = "content_md", nullable = false)
	private String contentMd;

	private String model;

	protected Report() {
	}

	public Report(Long instrumentId, LocalDate asOfDate, String contentMd, String model) {
		this.instrumentId = instrumentId;
		this.asOfDate = asOfDate;
		this.contentMd = contentMd;
		this.model = model;
	}

	public Long getId() {
		return id;
	}

	public Long getInstrumentId() {
		return instrumentId;
	}

	public LocalDate getAsOfDate() {
		return asOfDate;
	}

	public String getContentMd() {
		return contentMd;
	}

	public String getModel() {
		return model;
	}
}