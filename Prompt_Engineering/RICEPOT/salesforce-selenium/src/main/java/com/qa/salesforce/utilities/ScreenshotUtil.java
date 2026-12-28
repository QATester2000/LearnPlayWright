package com.qa.salesforce.utilities;

import com.qa.salesforce.constants.FrameworkConstants;
import com.qa.salesforce.driver.DriverFactory;
import org.openqa.selenium.OutputType;
import org.openqa.selenium.TakesScreenshot;
import org.openqa.selenium.WebDriver;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.logging.Level;
import java.util.logging.Logger;

public final class ScreenshotUtil {

    private static final Logger LOGGER = Logger.getLogger(ScreenshotUtil.class.getName());

    private ScreenshotUtil() {
    }

    public static String captureScreenshot(String testName) {
        try {
            WebDriver driver = DriverFactory.getDriver();
            if (!(driver instanceof TakesScreenshot)) {
                LOGGER.warning("Driver does not support screenshots.");
                return null;
            }
            byte[] screenshot = ((TakesScreenshot) driver).getScreenshotAs(OutputType.BYTES);
            Path screenshotDirectory = Paths.get(FrameworkConstants.SCREENSHOT_DIRECTORY);
            Files.createDirectories(screenshotDirectory);
            String timestamp = LocalDateTime.now().format(DateTimeFormatter.ofPattern(FrameworkConstants.SCREENSHOT_TIMESTAMP_PATTERN));
            String sanitizedTestName = testName.replaceAll("[^a-zA-Z0-9._-]", "_");
            Path destination = screenshotDirectory.resolve(sanitizedTestName + "_" + timestamp + ".png");
            Files.write(destination, screenshot);
            return destination.toAbsolutePath().toString();
        } catch (Exception e) {
            LOGGER.log(Level.WARNING, "Failed to capture screenshot for test: " + testName, e);
            return null;
        }
    }
}
