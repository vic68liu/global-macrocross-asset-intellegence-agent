package com.macrocross.backend.e5;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.math.BigDecimal;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.util.Base64;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.core.env.Environment;
import org.springframework.test.context.ActiveProfiles;

import com.macrocross.backend.domain.Instrument;
import com.macrocross.backend.domain.Signal;
import com.macrocross.backend.domain.SignalKey;
import com.macrocross.backend.repo.InstrumentRepository;
import com.macrocross.backend.repo.SignalRepository;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@ActiveProfiles("test")
class E5BackendTest {

	@Autowired
	private InstrumentRepository instruments;

	@Autowired
	private SignalRepository signals;

	@Autowired
	private Environment environment;

	private final HttpClient http = HttpClient.newHttpClient();

	private String base() {
		return "http://localhost:" + environment.getProperty("local.server.port");
	}

	private String basicAuth() {
		return "Basic " + Base64.getEncoder()
				.encodeToString("admin:admin".getBytes(StandardCharsets.UTF_8));
	}

	private Signal persistSignal(String horizon, LocalDate asOfDate) {
		Instrument instrument = instruments.findByCode("E5TEST")
				.orElseGet(() -> instruments.save(new Instrument("E5TEST", "E5 ETF", "ETF")));
		Signal signal = new Signal(instrument.getId(), asOfDate, horizon, "risk_on",
				new BigDecimal("72.5"), "bullish", new BigDecimal("0.810"), "low",
				"趋势分数跌破 40");
		return signals.save(signal);
	}

	@Test
	void jpaRoundtripMatchesSchema() {
		Signal saved = persistSignal("short", LocalDate.of(2030, 1, 2));

		Signal loaded = signals.findById(
				new SignalKey(saved.getInstrumentId(), saved.getAsOfDate(), "short")).orElseThrow();

		assertEquals("risk_on", loaded.getRegime());
		assertEquals(0, new BigDecimal("72.5").compareTo(loaded.getScore()));
		assertEquals("bullish", loaded.getLabel());
	}

	@Test
	void getSignalsReturnsPreloadedData() throws Exception {
		Signal saved = persistSignal("long", LocalDate.of(2030, 2, 3));

		HttpResponse<String> response = http.send(
				HttpRequest.newBuilder(URI.create(base() + "/api/signals")).GET().build(),
				HttpResponse.BodyHandlers.ofString());

		assertEquals(200, response.statusCode());
		assertTrue(response.body().contains("\"instrument\":\"E5TEST\""));
		assertTrue(response.body().contains("\"horizon\":\"long\""));
	}

	@Test
	void signalsResponseMatchesOpenApiContract() throws Exception {
		persistSignal("medium", LocalDate.of(2030, 3, 4));

		HttpResponse<String> response = http.send(
				HttpRequest.newBuilder(URI.create(base() + "/signals")).GET().build(),
				HttpResponse.BodyHandlers.ofString());

		assertEquals(200, response.statusCode());
		for (String field : new String[] { "instrument", "asOfDate", "horizon", "regime", "score",
				"label", "confidence", "riskLevel", "invalidation" }) {
			assertTrue(response.body().contains("\"" + field + "\""), "missing field " + field);
		}
	}

	@Test
	void adminEndpointsRequireAuthentication() throws Exception {
		HttpResponse<String> anonymous = http.send(
				HttpRequest.newBuilder(URI.create(base() + "/api/admin/factors")).GET().build(),
				HttpResponse.BodyHandlers.ofString());
		assertEquals(401, anonymous.statusCode());

		HttpResponse<String> authenticated = http.send(
				HttpRequest.newBuilder(URI.create(base() + "/api/admin/factors"))
						.header("Authorization", basicAuth())
						.GET()
						.build(),
				HttpResponse.BodyHandlers.ofString());
		assertEquals(200, authenticated.statusCode());
	}

	@Test
	void factorConfigCrud() throws Exception {
		String body = "{\"name\":\"e5_weight\",\"weight\":1.5,\"enabled\":true}";
		HttpResponse<String> created = http.send(
				HttpRequest.newBuilder(URI.create(base() + "/api/admin/factors"))
						.header("Authorization", basicAuth())
						.header("Content-Type", "application/json")
						.POST(HttpRequest.BodyPublishers.ofString(body))
						.build(),
				HttpResponse.BodyHandlers.ofString());
		assertEquals(200, created.statusCode());

		HttpResponse<String> listed = http.send(
				HttpRequest.newBuilder(URI.create(base() + "/api/admin/factors"))
						.header("Authorization", basicAuth())
						.GET()
						.build(),
				HttpResponse.BodyHandlers.ofString());
		assertTrue(listed.body().contains("e5_weight"));
	}
}