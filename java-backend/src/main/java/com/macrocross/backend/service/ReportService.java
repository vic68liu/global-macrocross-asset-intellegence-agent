package com.macrocross.backend.service;

import java.time.LocalDate;
import java.util.List;

import org.springframework.stereotype.Service;

import com.macrocross.backend.domain.Report;
import com.macrocross.backend.repo.ReportRepository;

@Service
public class ReportService {

	private final ReportRepository reports;

	public ReportService(ReportRepository reports) {
		this.reports = reports;
	}

	public Report generate(Long instrumentId, LocalDate asOfDate, String contentMd, String model) {
		return reports.save(new Report(instrumentId, asOfDate, contentMd, model));
	}

	public List<Report> list() {
		return reports.findAll();
	}

	public Report get(Long id) {
		return reports.findById(id).orElse(null);
	}
}