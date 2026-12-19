package com.macrocross.backend.web;

import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.macrocross.backend.domain.Instrument;
import com.macrocross.backend.domain.Signal;
import com.macrocross.backend.repo.InstrumentRepository;
import com.macrocross.backend.repo.SignalRepository;
import com.macrocross.backend.web.dto.SignalResponse;

@RestController
@RequestMapping({ "/signals", "/api/signals" })
public class SignalController {

	private final SignalRepository signals;
	private final InstrumentRepository instruments;

	public SignalController(SignalRepository signals, InstrumentRepository instruments) {
		this.signals = signals;
		this.instruments = instruments;
	}

	@GetMapping
	public List<SignalResponse> list(@RequestParam(name = "horizon", required = false) String horizon) {
		List<Signal> found = (horizon == null || horizon.isBlank())
				? signals.findAll()
				: signals.findByHorizon(horizon);
		Map<Long, String> codes = instruments.findAll().stream()
				.collect(Collectors.toMap(Instrument::getId, Instrument::getCode));
		return found.stream()
				.map(signal -> SignalResponse.from(signal,
						codes.getOrDefault(signal.getInstrumentId(),
								String.valueOf(signal.getInstrumentId()))))
				.toList();
	}
}