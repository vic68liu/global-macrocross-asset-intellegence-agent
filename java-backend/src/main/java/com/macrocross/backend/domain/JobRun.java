package com.macrocross.backend.domain;

import java.time.Instant;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "job_runs")
public class JobRun {

	@Id
	@GeneratedValue(strategy = GenerationType.IDENTITY)
	private Long id;

	@Column(name = "job_type", nullable = false)
	private String jobType;

	@Column(nullable = false)
	private String status;

	@Column(name = "started_at", nullable = false)
	private Instant startedAt;

	@Column(name = "finished_at")
	private Instant finishedAt;

	private String message;

	protected JobRun() {
	}

	public static JobRun start(String jobType) {
		JobRun run = new JobRun();
		run.jobType = jobType;
		run.status = "running";
		run.startedAt = Instant.now();
		return run;
	}

	public void succeed() {
		this.status = "success";
		this.finishedAt = Instant.now();
	}

	public void fail(String message) {
		this.status = "failed";
		this.finishedAt = Instant.now();
		this.message = message;
	}

	public Long getId() {
		return id;
	}

	public String getJobType() {
		return jobType;
	}

	public String getStatus() {
		return status;
	}

	public Instant getStartedAt() {
		return startedAt;
	}

	public Instant getFinishedAt() {
		return finishedAt;
	}

	public String getMessage() {
		return message;
	}
}