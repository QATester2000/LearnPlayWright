package com.qa.salesforce.pages;

import com.qa.salesforce.config.ConfigReader;
import com.qa.salesforce.exceptions.FrameworkException;
import org.openqa.selenium.By;
import org.openqa.selenium.ElementClickInterceptedException;
import org.openqa.selenium.InvalidElementStateException;
import org.openqa.selenium.NoSuchElementException;
import org.openqa.selenium.StaleElementReferenceException;
import org.openqa.selenium.TimeoutException;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;
import java.util.List;

public abstract class BasePage {

    protected final WebDriver driver;
    protected final WebDriverWait wait;

    protected BasePage(WebDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(ConfigReader.getInstance().getExplicitWaitSeconds()));
    }

    protected WebElement waitForVisibility(WebElement element, String elementName) {
        try {
            return wait.until(ExpectedConditions.visibilityOf(element));
        } catch (TimeoutException | NoSuchElementException | StaleElementReferenceException e) {
            throw new FrameworkException("Element not visible: " + elementName, e);
        }
    }

    protected void click(WebElement element, String elementName) {
        try {
            wait.until(ExpectedConditions.elementToBeClickable(element)).click();
        } catch (TimeoutException | NoSuchElementException | StaleElementReferenceException | ElementClickInterceptedException | InvalidElementStateException e) {
            throw new FrameworkException("Unable to click element: " + elementName, e);
        }
    }

    protected void type(WebElement element, String text, String elementName) {
        try {
            WebElement visibleElement = wait.until(ExpectedConditions.visibilityOf(element));
            visibleElement.clear();
            visibleElement.sendKeys(text);
        } catch (TimeoutException | NoSuchElementException | StaleElementReferenceException | InvalidElementStateException e) {
            throw new FrameworkException("Unable to type into element: " + elementName, e);
        }
    }

    protected String getText(WebElement element, String elementName) {
        try {
            return wait.until(ExpectedConditions.visibilityOf(element)).getText().trim();
        } catch (TimeoutException | NoSuchElementException | StaleElementReferenceException e) {
            throw new FrameworkException("Unable to read text from element: " + elementName, e);
        }
    }

    protected boolean isDisplayed(WebElement element, String elementName) {
        try {
            return wait.until(ExpectedConditions.visibilityOf(element)).isDisplayed();
        } catch (TimeoutException | NoSuchElementException | StaleElementReferenceException e) {
            throw new FrameworkException("Unable to verify visibility of element: " + elementName, e);
        }
    }

    protected void waitForInvisibility(WebElement element, String elementName) {
        try {
            wait.until(ExpectedConditions.invisibilityOf(element));
        } catch (TimeoutException | NoSuchElementException | StaleElementReferenceException e) {
            throw new FrameworkException("Element did not become invisible: " + elementName, e);
        }
    }

    protected boolean isElementPresentAndVisible(String xpath) {
        try {
            List<WebElement> elements = driver.findElements(By.xpath(xpath));
            for (WebElement element : elements) {
                if (element.isDisplayed()) {
                    return true;
                }
            }
            return false;
        } catch (Exception e) {
            throw new FrameworkException("Failed to check visibility of element: " + xpath, e);
        }
    }
}
