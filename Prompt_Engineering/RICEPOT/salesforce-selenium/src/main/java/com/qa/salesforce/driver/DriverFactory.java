package com.qa.salesforce.driver;

import com.qa.salesforce.config.ConfigReader;
import com.qa.salesforce.constants.FrameworkConstants;
import com.qa.salesforce.exceptions.FrameworkException;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;

import java.time.Duration;
import java.util.logging.Level;
import java.util.logging.Logger;

public final class DriverFactory {

    private static final Logger LOGGER = Logger.getLogger(DriverFactory.class.getName());
    private static final ThreadLocal<WebDriver> DRIVER = new ThreadLocal<>();

    private DriverFactory() {
    }

    public static WebDriver initDriver() {
        try {
            String browser = ConfigReader.getInstance().getBrowser();
            if (!FrameworkConstants.BROWSER_CHROME.equalsIgnoreCase(browser)) {
                throw new FrameworkException("Unsupported browser configured: " + browser);
            }
            ChromeOptions options = new ChromeOptions();
            if (ConfigReader.getInstance().isHeadless()) {
                options.addArguments("--headless=new");
            }
            options.addArguments("--disable-gpu", "--no-sandbox", "--disable-dev-shm-usage", "--window-size=1920,1080");
            WebDriver driver = new ChromeDriver(options);
            driver.manage().window().maximize();
            driver.manage().timeouts().pageLoadTimeout(Duration.ofSeconds(FrameworkConstants.PAGE_LOAD_TIMEOUT_SECONDS));
            driver.manage().timeouts().scriptTimeout(Duration.ofSeconds(FrameworkConstants.SCRIPT_TIMEOUT_SECONDS));
            DRIVER.set(driver);
            return driver;
        } catch (FrameworkException e) {
            DRIVER.remove();
            throw e;
        } catch (Exception e) {
            DRIVER.remove();
            throw new FrameworkException("Failed to initialize Chrome driver.", e);
        }
    }

    public static WebDriver getDriver() {
        WebDriver driver = DRIVER.get();
        if (driver == null) {
            throw new FrameworkException("WebDriver is not initialized for the current thread.");
        }
        return driver;
    }

    public static void quitDriver() {
        WebDriver driver = DRIVER.get();
        if (driver == null) {
            return;
        }
        try {
            driver.quit();
        } catch (Exception e) {
            LOGGER.log(Level.WARNING, "Failed to quit WebDriver cleanly.", e);
        } finally {
            DRIVER.remove();
        }
    }
}
