package com.qa.salesforce.config;

import com.qa.salesforce.constants.FrameworkConstants;
import com.qa.salesforce.exceptions.FrameworkException;

import java.io.IOException;
import java.io.InputStream;
import java.util.Properties;

public final class ConfigReader {

    private static ConfigReader instance;
    private final Properties properties;

    private ConfigReader() {
        properties = new Properties();
        try (InputStream stream = ConfigReader.class.getClassLoader().getResourceAsStream(FrameworkConstants.CONFIG_FILE)) {
            if (stream == null) {
                throw new FrameworkException("Configuration file not found on classpath: " + FrameworkConstants.CONFIG_FILE);
            }
            properties.load(stream);
        } catch (IOException e) {
            throw new FrameworkException("Failed to load configuration file: " + FrameworkConstants.CONFIG_FILE, e);
        }
    }

    public static synchronized ConfigReader getInstance() {
        if (instance == null) {
            instance = new ConfigReader();
        }
        return instance;
    }

    private String getValue(String propertyKey, String envKey, String defaultValue) {
        String environmentValue = System.getenv(FrameworkConstants.ENV_PREFIX + envKey);
        if (environmentValue != null && !environmentValue.trim().isEmpty()) {
            return environmentValue.trim();
        }
        String propertyValue = properties.getProperty(propertyKey);
        if (propertyValue == null || propertyValue.trim().isEmpty()) {
            return defaultValue;
        }
        return propertyValue.trim();
    }

    public String getBaseUrl() {
        return getValue("base.url", "BASE_URL", "");
    }

    public String getStagingUrl() {
        return getValue("staging.url", "STAGING_URL", "");
    }

    public String getTargetUrl() {
        String stagingUrl = getStagingUrl();
        if (!stagingUrl.isEmpty()) {
            return stagingUrl;
        }
        String baseUrl = getBaseUrl();
        if (baseUrl.isEmpty()) {
            throw new FrameworkException("Neither staging.url nor base.url is configured.");
        }
        return baseUrl;
    }

    public String getValidEmail() {
        return getValue("valid.email", "VALID_EMAIL", "");
    }

    public String getValidPassword() {
        return getValue("valid.password", "VALID_PASSWORD", "");
    }

    public String getInvalidEmail() {
        return getValue("invalid.email", "INVALID_EMAIL", "invalid.user@example.invalid");
    }

    public String getInvalidPassword() {
        return getValue("invalid.password", "INVALID_PASSWORD", "Invalid@12345");
    }

    public boolean isHeadless() {
        return Boolean.parseBoolean(getValue("headless", "HEADLESS", "false"));
    }

    public int getExplicitWaitSeconds() {
        String value = getValue("explicit.wait", "EXPLICIT_WAIT", String.valueOf(FrameworkConstants.DEFAULT_EXPLICIT_WAIT_SECONDS));
        try {
            return Integer.parseInt(value);
        } catch (NumberFormatException e) {
            throw new FrameworkException("Invalid explicit.wait value: " + value, e);
        }
    }

    public String getBrowser() {
        return getValue("browser", "BROWSER", FrameworkConstants.BROWSER_CHROME);
    }
}
