package com.macrocross.backend.web;

import java.math.BigDecimal;
import java.util.List;

import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.macrocross.backend.domain.FactorConfig;
import com.macrocross.backend.repo.FactorConfigRepository;

@RestController
@RequestMapping("/api/admin/factors")
public class FactorConfigController {

	public record FactorConfigRequest(String name, BigDecimal weight, Boolean enabled) {
	}

	public record FactorConfigResponse(String name, BigDecimal weight, boolean enabled) {
		static FactorConfigResponse from(FactorConfig config) {
			return new FactorConfigResponse(config.getName(), config.getWeight(), config.isEnabled());
		}
	}

	private final FactorConfigRepository configs;

	public FactorConfigController(FactorConfigRepository configs) {
		this.configs = configs;
	}

	@GetMapping
	public List<FactorConfigResponse> list() {
		return configs.findAll().stream().map(FactorConfigResponse::from).toList();
	}

	@PostMapping
	public FactorConfigResponse create(@RequestBody FactorConfigRequest request) {
		BigDecimal weight = request.weight() == null ? BigDecimal.ZERO : request.weight();
		boolean enabled = request.enabled() == null || request.enabled();
		FactorConfig saved = configs.save(new FactorConfig(request.name(), weight, enabled));
		return FactorConfigResponse.from(saved);
	}

	@DeleteMapping("/{name}")
	public void delete(@PathVariable String name) {
		configs.deleteById(name);
	}
}