package com.macrocross.backend.job;

import org.springframework.stereotype.Component;

import com.macrocross.backend.domain.JobRun;
import com.macrocross.backend.repo.JobRunRepository;

@Component
public class JobRunner {

	@FunctionalInterface
	public interface ThrowingRunnable {
		void run() throws Exception;
	}

	private final JobRunRepository runs;

	public JobRunner(JobRunRepository runs) {
		this.runs = runs;
	}

	public JobRun run(String jobType, ThrowingRunnable task, int maxAttempts) {
		JobRun job = runs.save(JobRun.start(jobType));
		int attempts = Math.max(1, maxAttempts);
		String lastError = "unknown error";
		for (int attempt = 1; attempt <= attempts; attempt++) {
			try {
				task.run();
				job.succeed();
				return runs.save(job);
			}
			catch (Exception exception) {
				lastError = exception.getMessage();
			}
		}
		job.fail(lastError);
		return runs.save(job);
	}
}