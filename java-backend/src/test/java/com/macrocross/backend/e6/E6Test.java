package com.macrocross.backend.e6;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDate;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;

import com.macrocross.backend.alert.AlertEngine;
import com.macrocross.backend.alert.FeishuClient;
import com.macrocross.backend.alert.FeishuSigner;
import com.macrocross.backend.alert.FeishuTransport;
import com.macrocross.backend.domain.JobRun;
import com.macrocross.backend.domain.Report;
import com.macrocross.backend.job.JobRunner;
import com.macrocross.backend.repo.ReportRepository;
import com.macrocross.backend.service.ReportService;

@SpringBootTest
@ActiveProfiles("test")
class E6Test {

	@Autowired
	private JobRunner runner;

	@Autowired
	private ReportService reportService;

	@Autowired
	private ReportRepository reports;

	private static final class FakeTransport implements FeishuTransport {
		private final int failTimes;
		private int attempts;
		private String lastBody;

		private FakeTransport(int failTimes) {
			this.failTimes = failTimes;
		}

		@Override
		public void post(String webhook, String body) {
			attempts++;
			lastBody = body;
			if (attempts <= failTimes) {
				throw new IllegalStateException("transient failure");
			}
		}
	}

	@Test
	void jobRunnerRecordsSuccess() {
		JobRun job = runner.run("ingest_prices", () -> {
		}, 3);

		assertEquals("success", job.getStatus());
		assertNotNull(job.getFinishedAt());
	}

	@Test
	void jobRunnerRecordsFailureAfterRetries() {
		JobRun job = runner.run("ingest_macro", () -> {
			throw new IllegalStateException("boom");
		}, 2);

		assertEquals("failed", job.getStatus());
		assertTrue(job.getMessage().contains("boom"));
	}

	@Test
	void jobRunnerRetriesUntilSuccess() {
		int[] calls = { 0 };

		JobRun job = runner.run("compute_signals", () -> {
			calls[0]++;
			if (calls[0] < 2) {
				throw new IllegalStateException("first attempt fails");
			}
		}, 3);

		assertEquals("success", job.getStatus());
		assertEquals(2, calls[0]);
	}

	@Test
	void feishuSignatureMatchesOfficialVector() {
		assertEquals("FW06sV98dJlmB07TC2kBBUSpkGrDmWP+mE2IRa7SQhA=",
				FeishuSigner.sign("1599360473", "test_secret"));
	}

	@Test
	void feishuClientRetriesThenSucceeds() {
		FakeTransport transport = new FakeTransport(1);
		FeishuClient client = new FeishuClient(transport, 3, 0);

		assertTrue(client.sendText("https://example.com/hook", "secret", "hi"));
		assertEquals(2, transport.attempts);
		assertTrue(transport.lastBody.contains("\"sign\":\""));
	}

	@Test
	void feishuClientWithoutSecretOmitsSign() {
		FakeTransport transport = new FakeTransport(0);
		FeishuClient client = new FeishuClient(transport, 1, 0);

		assertTrue(client.sendText("https://example.com/hook", "", "hi"));
		assertFalse(transport.lastBody.contains("\"sign\""));
	}

	@Test
	void alertEngineFiresOnlyAtBoundaries() {
		AlertEngine engine = new AlertEngine();

		assertTrue(engine.evaluate(new AlertEngine.AlertContext(null, null, 20.0, false))
				.contains("score_out_of_range"));
		assertFalse(engine.evaluate(new AlertEngine.AlertContext(null, null, 20.1, false))
				.contains("score_out_of_range"));
		assertTrue(engine.evaluate(new AlertEngine.AlertContext(null, null, 80.0, false))
				.contains("score_out_of_range"));
		assertFalse(engine.evaluate(new AlertEngine.AlertContext(null, null, 79.9, false))
				.contains("score_out_of_range"));

		assertTrue(engine.evaluate(
				new AlertEngine.AlertContext("risk_on", "risk_off", 50.0, false))
				.contains("regime_change"));
		assertTrue(engine.evaluate(new AlertEngine.AlertContext(null, null, 50.0, true))
				.contains("high_impact_news"));
	}

	@Test
	void reportGenerationPersists() {
		Report generated = reportService.generate(9L, LocalDate.of(2024, 1, 2), "# 研报", "gpt");

		assertNotNull(generated.getId());
		Report loaded = reports.findById(generated.getId()).orElseThrow();
		assertEquals("# 研报", loaded.getContentMd());
	}
}