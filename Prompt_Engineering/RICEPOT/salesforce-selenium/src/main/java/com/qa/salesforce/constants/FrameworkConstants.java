package com.qa.salesforce.constants;

public final class FrameworkConstants {

    public static final String CONFIG_FILE = "config.properties";
    public static final String ENV_PREFIX = "SF_";
    public static final int DEFAULT_EXPLICIT_WAIT_SECONDS = 20;
    public static final int PAGE_LOAD_TIMEOUT_SECONDS = 30;
    public static final int SCRIPT_TIMEOUT_SECONDS = 30;
    public static final int RETRY_COUNT = 1;
    public static final String SCREENSHOT_DIRECTORY = "target/screenshots";
    public static final String SCREENSHOT_TIMESTAMP_PATTERN = "yyyyMMdd_HHmmss";
    public static final String BROWSER_CHROME = "chrome";

    private FrameworkConstants() {
    }
}
