package com.qa.salesforce.base;

import com.qa.salesforce.config.ConfigReader;
import com.qa.salesforce.driver.DriverFactory;
import com.qa.salesforce.exceptions.FrameworkException;
import com.qa.salesforce.pages.LoginPage;
import org.testng.annotations.AfterMethod;
import org.testng.annotations.BeforeMethod;

public abstract class BaseTest {

    protected LoginPage loginPage;

    @BeforeMethod(alwaysRun = true)
    public void setUp() {
        try {
            DriverFactory.initDriver();
            DriverFactory.getDriver().get(ConfigReader.getInstance().getTargetUrl());
            loginPage = new LoginPage(DriverFactory.getDriver());
        } catch (FrameworkException e) {
            DriverFactory.quitDriver();
            throw e;
        } catch (Exception e) {
            DriverFactory.quitDriver();
            throw new FrameworkException("Test setup failed while initializing driver or navigating to target URL.", e);
        }
    }

    @AfterMethod(alwaysRun = true)
    public void tearDown() {
        try {
            DriverFactory.quitDriver();
        } catch (Exception e) {
            throw new FrameworkException("Test teardown failed while quitting driver.", e);
        } finally {
            loginPage = null;
        }
    }
}
