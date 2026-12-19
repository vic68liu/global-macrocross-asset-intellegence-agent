package com.macrocross.backend.alert;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;

public class HttpFeishuTransport implements FeishuTransport {

	private final HttpClient http = HttpClient.newHttpClient();

	@Override
	public void post(String webhook, String body) throws Exception {
		HttpRequest request = HttpRequest.newBuilder(URI.create(webhook))
				.header("Content-Type", "application/json")
				.POST(HttpRequest.BodyPublishers.ofString(body))
				.build();
		HttpResponse<String> response = http.send(request, HttpResponse.BodyHandlers.ofString());
		if (response.statusCode() >= 300) {
			throw new IllegalStateException("feishu returned " + response.statusCode());
		}
	}
}