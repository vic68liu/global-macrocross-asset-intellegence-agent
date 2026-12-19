package com.macrocross.backend.alert;

@FunctionalInterface
public interface FeishuTransport {

	void post(String webhook, String body) throws Exception;
}