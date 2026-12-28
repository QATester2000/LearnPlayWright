package com.qa.salesforce.pages;

import com.qa.salesforce.config.ConfigReader;
import com.qa.salesforce.exceptions.FrameworkException;
import org.openqa.selenium.By;
import org.openqa.selenium.TimeoutException;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.FindBy;
import org.openqa.selenium.support.PageFactory;
import org.openqa.selenium.support.pagefactory.AjaxElementLocatorFactory;

import java.util.List;

public class LoginPage extends BasePage {

    private static final String USERNAME_XPATH = "//input[@id='username']";
    private static final String PASSWORD_XPATH = "//input[@id='password']";
    private static final String LOGIN_BUTTON_XPATH = "//input[@id='Login']";
    private static final String REMEMBER_ME_XPATH = "//input[@id='rememberUn']";
    private static final String ERROR_MESSAGE_XPATH = "//div[@id='error']";

    @FindBy(xpath = USERNAME_XPATH)
    private WebElement usernameInput;

    @FindBy(xpath = PASSWORD_XPATH)
    private WebElement passwordInput;

    @FindBy(xpath = LOGIN_BUTTON_XPATH)
    private WebElement loginButton;

    @FindBy(xpath = REMEMBER_ME_XPATH)
    private WebElement rememberMeCheckbox;

    @FindBy(xpath = ERROR_MESSAGE_XPATH)
    private WebElement errorMessage;

    public LoginPage(WebDriver driver) {
        super(driver);
        PageFactory.initElements(new AjaxElementLocatorFactory(driver, ConfigReader.getInstance().getExplicitWaitSeconds()), this);
    }

    public void enterUsername(String username) {
        try {
            type(usernameInput, username, "Username field");
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to enter username on login page.", e);
        }
    }

    public void enterPassword(String password) {
        try {
            type(passwordInput, password, "Password field");
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to enter password on login page.", e);
        }
    }

    public void clickLoginButton() {
        try {
            click(loginButton, "Log In button");
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to click Log In button.", e);
        }
    }

    public void waitForPasswordField() {
        try {
            waitForVisibility(passwordInput, "Password field");
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Password field did not become visible.", e);
        }
    }

    public void advanceToPasswordStep(String username) {
        try {
            enterUsername(username);
            if (!isPasswordFieldPresent()) {
                clickLoginButton();
            }
            waitForPasswordField();
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to advance to the password step.", e);
        }
    }

    public void login(String username, String password) {
        try {
            advanceToPasswordStep(username);
            enterPassword(password);
            clickLoginButton();
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to perform login.", e);
        }
    }

    public void setRememberMe(boolean shouldBeSelected) {
        try {
            WebElement checkbox = waitForVisibility(rememberMeCheckbox, "Remember Me checkbox");
            if (checkbox.isSelected() != shouldBeSelected) {
                click(rememberMeCheckbox, "Remember Me checkbox");
            }
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to set Remember Me checkbox state.", e);
        }
    }

    public void toggleRememberMe() {
        try {
            click(rememberMeCheckbox, "Remember Me checkbox");
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to toggle Remember Me checkbox.", e);
        }
    }

    public boolean isRememberMeSelected() {
        try {
            return waitForVisibility(rememberMeCheckbox, "Remember Me checkbox").isSelected();
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to read Remember Me checkbox state.", e);
        }
    }

    public String getErrorMessage() {
        try {
            return getText(errorMessage, "Login error message");
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to read login error message.", e);
        }
    }

    public boolean isErrorMessageDisplayed() {
        try {
            return isElementPresentAndVisible(ERROR_MESSAGE_XPATH);
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to verify login error message visibility.", e);
        }
    }

    public boolean isUsernameDisplayed() {
        try {
            return isDisplayed(usernameInput, "Username field");
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to verify username field visibility.", e);
        }
    }

    public boolean isPasswordDisplayed() {
        try {
            return isDisplayed(passwordInput, "Password field");
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to verify password field visibility.", e);
        }
    }

    public boolean isLoginButtonDisplayed() {
        try {
            return isDisplayed(loginButton, "Log In button");
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to verify Log In button visibility.", e);
        }
    }

    public boolean isRememberMeDisplayed() {
        try {
            return isDisplayed(rememberMeCheckbox, "Remember Me checkbox");
        } catch (FrameworkException e) {
            throw e;
        } catch (Exception e) {
            throw new FrameworkException("Failed to verify Remember Me checkbox visibility.", e);
        }
    }

    public boolean waitForUrlToChange(String originalUrl) {
        try {
            return wait.until(webDriver -> !webDriver.getCurrentUrl().equals(originalUrl));
        } catch (TimeoutException e) {
            throw new FrameworkException("URL did not change from: " + originalUrl + ". Current URL: " + driver.getCurrentUrl(), e);
        } catch (Exception e) {
            throw new FrameworkException("Failed while waiting for URL to change from: " + originalUrl, e);
        }
    }

    private boolean isPasswordFieldPresent() {
        try {
            List<WebElement> fields = driver.findElements(By.xpath(PASSWORD_XPATH));
            for (WebElement field : fields) {
                if (field.isDisplayed()) {
                    return true;
                }
            }
            return false;
        } catch (Exception e) {
            throw new FrameworkException("Failed to check password field presence.", e);
        }
    }
}
