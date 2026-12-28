package com.qa.salesforce.listeners;

import com.qa.salesforce.utilities.ScreenshotUtil;
import org.testng.ITestContext;
import org.testng.ITestListener;
import org.testng.ITestResult;

import java.util.logging.Logger;

public class TestListener implements ITestListener {

    private static final Logger LOGGER = Logger.getLogger(TestListener.class.getName());

    @Override
    public void onStart(ITestContext context) {
        LOGGER.info("SUITE STARTED: " + context.getName());
    }

    @Override
    public void onTestStart(ITestResult result) {
        LOGGER.info("STARTED: " + result.getMethod().getMethodName());
    }

    @Override
    public void onTestSuccess(ITestResult result) {
        LOGGER.info("PASSED: " + result.getMethod().getMethodName());
    }

    @Override
    public void onTestFailure(ITestResult result) {
        String screenshotPath = ScreenshotUtil.captureScreenshot(result.getMethod().getMethodName());
        LOGGER.severe("FAILED: " + result.getMethod().getMethodName() + " | Screenshot: " + screenshotPath);
        if (result.getThrowable() != null) {
            LOGGER.severe("Failure reason: " + result.getThrowable().getMessage());
        }
    }

    @Override
    public void onTestSkipped(ITestResult result) {
        LOGGER.warning("SKIPPED: " + result.getMethod().getMethodName());
    }

    @Override
    public void onFinish(ITestContext context) {
        LOGGER.info("SUITE FINISHED: " + context.getName());
    }
}
