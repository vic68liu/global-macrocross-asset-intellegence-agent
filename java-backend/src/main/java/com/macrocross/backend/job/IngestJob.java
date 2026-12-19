package com.macrocross.backend.job;

import org.quartz.DisallowConcurrentExecution;
import org.quartz.Job;
import org.quartz.JobExecutionContext;
import org.quartz.JobExecutionException;
import org.springframework.stereotype.Component;

@Component
@DisallowConcurrentExecution
public class IngestJob implements Job {

	private final JobRunner runner;
	private final PythonJobClient python;

	public IngestJob(JobRunner runner, PythonJobClient python) {
		this.runner = runner;
		this.python = python;
	}

	@Override
	public void execute(JobExecutionContext context) throws JobExecutionException {
		runner.run("compute_signals", () -> python.trigger("compute_signals"), 3);
	}
}