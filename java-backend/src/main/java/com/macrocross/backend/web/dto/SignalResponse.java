package com.macrocross.backend.web.dto;

import java.math.BigDecimal;
import java.time.LocalDate;

import com.macrocross.backend.domain.Signal;

public record SignalResponse(String instrument, LocalDate asOfDate, String horizon, String regime,
		BigDecimal score, String label, BigDecimal confidence, String riskLevel, String invalidation) {

	public static SignalResponse from(Signal signal, String instrumentCode) {
		return new SignalResponse(instrumentCode, signal.getAsOfDate(), signal.getHorizon(),
				signal.getRegime(), signal.getScore(), signal.getLabel(), signal.getConfidence(),
				signal.getRiskLevel(), signal.getInvalidation());
	}
}