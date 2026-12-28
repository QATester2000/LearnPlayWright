package com.qa.salesforce.tests;

import com.qa.salesforce.base.BaseTest;
import com.qa.salesforce.config.ConfigReader;
import com.qa.salesforce.driver.DriverFactory;
import com.qa.salesforce.listeners.RetryAnalyzer;
import org.testng.Assert;
import org.testng.annotations.Test;

public class ValidLoginTest extends BaseTest {

    @Test(priority = 0, description = "Verify login page UI elements are displayed", retryAnalyzer = RetryAnalyzer.class)
    public void verifyLoginPageUiElements() {
        try {
            Assert.assertTrue(loginPage.isUsernameDisplayed(), "Username field is not displayed.");
            Assert.assertTrue(loginPage.isLoginButtonDisplayed(), "Log In button is not displayed.");
            Assert.assertTrue(loginPage.isRememberMeDisplayed(), "Remember Me checkbox is not displayed.");
            String username = resolveUsername();
            loginPage.advanceToPasswordStep(username);
            Assert.assertTrue(loginPage.isPasswordDisplayed(), "Password field is not displayed.");
            Assert.assertTrue(loginPage.isLoginButtonDisplayed(), "Log In button is not displayed on the password step.");
        } catch (AssertionError e) {
            throw e;
        } catch (Exception e) {
            Assert.fail("UI verification failed: " + e.getMessage(), e);
        }
    }

    @Test(priority = 1, description = "Verify login with valid credentials", retryAnalyzer = RetryAnalyzer.class)
    public void validLoginTest() {
        try {
            String email = ConfigReader.getInstance().getValidEmail();
            String password = ConfigReader.getInstance().getValidPassword();
            Assert.assertFalse(email.isEmpty(), "Valid email is not configured.");
            Assert.assertFalse(password.isEmpty(), "Valid password is not configured.");
            loginPage.advanceToPasswordStep(email);
            String urlBeforeFinalSubmit = DriverFactory.getDriver().getCurrentUrl();
            loginPage.enterPassword(password);
            loginPage.clickLoginButton();
            Assert.assertTrue(loginPage.waitForUrlToChange(urlBeforeFinalSubmit), "URL did not change after valid login attempt.");
            Assert.assertFalse(loginPage.isErrorMessageDisplayed(), "Error message is displayed for valid login.");
        } catch (AssertionError e) {
            throw e;
        } catch (Exception e) {
            Assert.fail("Valid login test failed: " + e.getMessage(), e);
        }
    }

    @Test(priority = 2, description = "Verify Remember Me functionality", retryAnalyzer = RetryAnalyzer.class)
    public void rememberMeTest() {
        try {
            loginPage.setRememberMe(true);
            Assert.assertTrue(loginPage.isRememberMeSelected(), "Remember Me checkbox is not selected.");
            loginPage.setRememberMe(false);
            Assert.assertFalse(loginPage.isRememberMeSelected(), "Remember Me checkbox is still selected.");
        } catch (AssertionError e) {
            throw e;
        } catch (Exception e) {
            Assert.fail("Remember Me test failed: " + e.getMessage(), e);
        }
    }

    private String resolveUsername() {
        String validEmail = ConfigReader.getInstance().getValidEmail();
        return validEmail.isEmpty() ? ConfigReader.getInstance().getInvalidEmail() : validEmail;
    }
}
