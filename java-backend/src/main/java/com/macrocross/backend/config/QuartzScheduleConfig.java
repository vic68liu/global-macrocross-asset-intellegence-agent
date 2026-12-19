package com.macrocross.backend.config;

import org.quartz.CronScheduleBuilder;
import org.quartz.JobBuilder;
import org.quartz.JobDetail;
import org.quartz.Trigger;
import org.quartz.TriggerBuilder;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import com.macrocross.backend.job.IngestJob;

@Configuration
@ConditionalOnProperty(name = "app.schedule.enabled", havingValue = "true")
public class QuartzScheduleConfig {

	@Bean
	JobDetail ingestJobDetail() {
		return JobBuilder.newJob(IngestJob.class)
				.withIdentity("ingestJob")
				.storeDurably()
				.build();
	}

	@Bean
	Trigger ingestTrigger(JobDetail ingestJobDetail) {
		return TriggerBuilder.newTrigger()
				.forJob(ingestJobDetail)
				.withIdentity("ingestTrigger")
				.withSchedule(CronScheduleBuilder.cronSchedule("0 0 8 * * ?"))
				.build();
	}
}