package com.macrocross.backend.alert;

import java.time.Instant;

public class FeishuClient {

	private final FeishuTransport transport;
	private final int maxAttempts;
	private final long backoffMillis;

	public FeishuClient(FeishuTransport transport) {
		this(transport, 3, 0L);
	}

	public FeishuClient(FeishuTransport transport, int maxAttempts, long backoffMillis) {
		this.transport = transport;
		this.maxAttempts = Math.max(1, maxAttempts);
		this.backoffMillis = Math.max(0L, backoffMillis);
	}

	public boolean sendText(String webhook, String secret, String text) {
		long timestamp = Instant.now().getEpochSecond();
		String sign = (secret == null || secret.isBlank())
				? null
				: FeishuSigner.sign(String.valueOf(timestamp), secret);
		String body = buildBody(timestamp, sign, text);

		for (int attempt = 1; attempt <= maxAttempts; attempt++) {
			try {
				transport.post(webhook, body);
				return true;
			}
			catch (Exception exception) {
				if (attempt >= maxAttempts) {
					return false;
				}
				sleep();
			}
		}
		return false;
	}

	static String buildBody(long timestamp, String sign, String text) {
		String signPart = sign == null ? "" : ",\"sign\":\"" + sign + "\"";
		return "{\"timestamp\":\"" + timestamp + "\"" + signPart
				+ ",\"msg_type\":\"text\",\"content\":{\"text\":\"" + escape(text) + "\"}}";
	}

	private static String escape(String value) {
		return value.replace("\\", "\\\\").replace("\"", "\\\"");
	}

	private void sleep() {
		if (backoffMillis == 0) {
			return;
		}
		try {
			Thread.sleep(backoffMillis);
		}
		catch (InterruptedException interrupted) {
			Thread.currentThread().interrupt();
		}
	}
}