package com.qa.salesforce.listeners;

import com.qa.salesforce.constants.FrameworkConstants;
import org.testng.IRetryAnalyzer;
import org.testng.ITestResult;

import java.util.logging.Logger;

public class RetryAnalyzer implements IRetryAnalyzer {

    private static final Logger LOGGER = Logger.getLogger(RetryAnalyzer.class.getName());
    private final ThreadLocal<Integer> retryCount = ThreadLocal.withInitial(() -> 0);

    @Override
    public boolean retry(ITestResult result) {
        int currentCount = retryCount.get();
        if (currentCount < FrameworkConstants.RETRY_COUNT) {
            retryCount.set(currentCount + 1);
            LOGGER.warning("RETRYING: " + result.getMethod().getMethodName() + " | Attempt " + (currentCount + 1));
            return true;
        }
        return false;
    }
}
