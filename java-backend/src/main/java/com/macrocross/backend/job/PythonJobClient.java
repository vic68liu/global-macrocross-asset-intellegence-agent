package com.macrocross.backend.job;

public interface PythonJobClient {

	void trigger(String jobType) throws Exception;
}