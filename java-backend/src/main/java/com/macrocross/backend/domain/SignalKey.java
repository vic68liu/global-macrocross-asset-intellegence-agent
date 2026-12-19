package com.macrocross.backend.domain;

import java.io.Serializable;
import java.time.LocalDate;
import java.util.Objects;

public class SignalKey implements Serializable {

	private Long instrumentId;
	private LocalDate asOfDate;
	private String horizon;

	public SignalKey() {
	}

	public SignalKey(Long instrumentId, LocalDate asOfDate, String horizon) {
		this.instrumentId = instrumentId;
		this.asOfDate = asOfDate;
		this.horizon = horizon;
	}

	@Override
	public boolean equals(Object other) {
		if (this == other) {
			return true;
		}
		if (!(other instanceof SignalKey key)) {
			return false;
		}
		return Objects.equals(instrumentId, key.instrumentId)
				&& Objects.equals(asOfDate, key.asOfDate)
				&& Objects.equals(horizon, key.horizon);
	}

	@Override
	public int hashCode() {
		return Objects.hash(instrumentId, asOfDate, horizon);
	}
}