package com.macrocross.backend.alert;

import java.util.ArrayList;
import java.util.List;

/** Threshold alert rules (E6-004): fire only when a boundary is crossed. */
public class AlertEngine {

	public record AlertContext(String previousRegime, String currentRegime, double score,
			boolean highImpactNews) {
	}

	private final double scoreLow;
	private final double scoreHigh;

	public AlertEngine() {
		this(20.0, 80.0);
	}

	public AlertEngine(double scoreLow, double scoreHigh) {
		this.scoreLow = scoreLow;
		this.scoreHigh = scoreHigh;
	}

	public List<String> evaluate(AlertContext context) {
		List<String> reasons = new ArrayList<>();
		if (context.previousRegime() != null && context.currentRegime() != null
				&& !context.previousRegime().equals(context.currentRegime())) {
			reasons.add("regime_change");
		}
		if (context.score() <= scoreLow || context.score() >= scoreHigh) {
			reasons.add("score_out_of_range");
		}
		if (context.highImpactNews()) {
			reasons.add("high_impact_news");
		}
		return reasons;
	}
}