package com.qa.salesforce.tests;

import com.qa.salesforce.base.BaseTest;
import com.qa.salesforce.config.ConfigReader;
import com.qa.salesforce.listeners.RetryAnalyzer;
import org.testng.Assert;
import org.testng.annotations.Test;

public class InvalidLoginTest extends BaseTest {

    @Test(priority = 0, description = "Verify login fails with an empty username", retryAnalyzer = RetryAnalyzer.class)
    public void emptyUsernameTest() {
        try {
            loginPage.clickLoginButton();
            String error = loginPage.getErrorMessage().toLowerCase();
            Assert.assertTrue(error.contains("please enter your username"), "Unexpected error message: " + error);
        } catch (AssertionError e) {
            throw e;
        } catch (Exception e) {
            Assert.fail("Empty username test failed: " + e.getMessage(), e);
        }
    }

    @Test(priority = 1, description = "Verify login fails with an empty password", retryAnalyzer = RetryAnalyzer.class)
    public void emptyPasswordTest() {
        try {
            loginPage.advanceToPasswordStep(resolveUsername());
            loginPage.clickLoginButton();
            String error = loginPage.getErrorMessage().toLowerCase();
            Assert.assertTrue(error.contains("please enter your password"), "Unexpected error message: " + error);
        } catch (AssertionError e) {
            throw e;
        } catch (Exception e) {
            Assert.fail("Empty password test failed: " + e.getMessage(), e);
        }
    }

    @Test(priority = 2, description = "Verify login fails with an invalid username", retryAnalyzer = RetryAnalyzer.class)
    public void invalidUsernameTest() {
        try {
            String password = ConfigReader.getInstance().getValidPassword();
            if (password.isEmpty()) {
                password = ConfigReader.getInstance().getInvalidPassword();
            }
            loginPage.login(ConfigReader.getInstance().getInvalidEmail(), password);
            String error = loginPage.getErrorMessage().toLowerCase();
            Assert.assertTrue(error.contains("username and password") || error.contains("login attempt has failed"), "Unexpected error message: " + error);
        } catch (AssertionError e) {
            throw e;
        } catch (Exception e) {
            Assert.fail("Invalid username test failed: " + e.getMessage(), e);
        }
    }

    @Test(priority = 3, description = "Verify login fails with an invalid password", retryAnalyzer = RetryAnalyzer.class)
    public void invalidPasswordTest() {
        try {
            loginPage.login(resolveUsername(), ConfigReader.getInstance().getInvalidPassword());
            String error = loginPage.getErrorMessage().toLowerCase();
            Assert.assertTrue(error.contains("username and password") || error.contains("login attempt has failed"), "Unexpected error message: " + error);
        } catch (AssertionError e) {
            throw e;
        } catch (Exception e) {
            Assert.fail("Invalid password test failed: " + e.getMessage(), e);
        }
    }

    private String resolveUsername() {
        String validEmail = ConfigReader.getInstance().getValidEmail();
        return validEmail.isEmpty() ? ConfigReader.getInstance().getInvalidEmail() : validEmail;
    }
}
