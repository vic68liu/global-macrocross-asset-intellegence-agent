package com.macrocross.backend.web;

import java.util.List;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.macrocross.backend.domain.Report;
import com.macrocross.backend.service.ReportService;

@RestController
@RequestMapping("/api/reports")
public class ReportController {

	private final ReportService reports;

	public ReportController(ReportService reports) {
		this.reports = reports;
	}

	@GetMapping
	public List<Report> list() {
		return reports.list();
	}

	@GetMapping("/{id}")
	public Report get(@PathVariable Long id) {
		return reports.get(id);
	}
}