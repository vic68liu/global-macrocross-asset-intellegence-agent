package com.macrocross.backend.alert;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.Base64;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

public final class FeishuSigner {

	private FeishuSigner() {
	}

	/** Official Feishu custom-bot signature: base64(HMAC-SHA256(key=ts+"\\n"+secret, "")) */
	public static String sign(String timestamp, String secret) {
		try {
			String stringToSign = timestamp + "\n" + secret;
			Mac mac = Mac.getInstance("HmacSHA256");
			mac.init(new SecretKeySpec(stringToSign.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
			return Base64.getEncoder().encodeToString(mac.doFinal(new byte[0]));
		}
		catch (GeneralSecurityException exception) {
			throw new IllegalStateException("failed to sign feishu payload", exception);
		}
	}
}