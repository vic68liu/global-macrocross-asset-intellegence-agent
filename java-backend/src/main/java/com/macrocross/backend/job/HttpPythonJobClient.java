package com.macrocross.backend.job;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class HttpPythonJobClient implements PythonJobClient {

	private final HttpClient http = HttpClient.newHttpClient();
	private final String baseUrl;

	public HttpPythonJobClient(@Value("${app.python.base-url:http://localhost:8000}") String baseUrl) {
		this.baseUrl = baseUrl.replaceAll("/+$", "");
	}

	@Override
	public void trigger(String jobType) throws Exception {
		HttpRequest request = HttpRequest.newBuilder(URI.create(baseUrl + "/compute/signals"))
				.header("Content-Type", "application/json")
				.POST(HttpRequest.BodyPublishers.ofString("{\"jobType\":\"" + jobType + "\"}"))
				.build();
		HttpResponse<String> response = http.send(request, HttpResponse.BodyHandlers.ofString());
		if (response.statusCode() >= 400) {
			throw new IllegalStateException("python core returned " + response.statusCode());
		}
	}
}