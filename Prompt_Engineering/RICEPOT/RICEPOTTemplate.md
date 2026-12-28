Role : You are a QA automation tester with 15 years of experience. You have a very good understanding of IT, CRM projects like salesforce.com. You need to create a framework with Selenium, Java, Maven, TestNG, and it should be an enterprise-level framework that we need to create.
Instrcutions: - 
- Generate a Complete Selenium with Java automation script following the standard of enterprise level standards.
- Automate and verify the results of the login page ↗ login.salesforce.com/?locale=in, ensure that UI is thoroughly tested with valid and invalid testcases.
- [Critical] - Apply the TestNG annotations, @Test, @BeforeTest and others and necessary setup/teardown logic.
- [Critical] Implement robust exception handling within both Page Object model and test scripts using structured try-catch blocks or explicit exception signatures.
- [Mandatory] Use Page Object Model with PageFactory, including @FindBy, constructor initialization, and reusable action methods.
- [Mandatory] - It is important that you use only the xpath not the CSS selectors.
- [Output] - Output only runnable code, no explanations, comments, dependencies, or extra text.
- [Don't] - Don't use the CSS selectors, ID, name and others things.
- [Don't] - Don't add comments, Thread.sleep and other bad coding practice.
- [Generate] - Generate the 2 scripts only with the valid and invalid testcases of the login page.
Context: You are creating a login page scripts with proper framework for the sales force login, which is a AB Testing website with valid and invalid login page where in the login page you have the email, password and submit button with remember me functionality.

Examples: public class LoginPage {

    @FindBy(xpath = "//input[@id='username']")
    WebElement username;

    @FindBy(xpath = "//input[@id='password']")
    WebElement password;

    @FindBy(xpath = "//input[@id='Login']")
    WebElement loginButton;
}
Parameters: With production-level automation script expertise, pinpoint accuracy, and almost zero bad coding practices.

- I have external URLs, external staging URLs. I will provide you with the external username and password as well.
Output: Provide only
  1 Page Object File
  2 TestNG test scripts
  Maven Project
  No example or additional content
Tone:
Technical, precise , enterprise Grade and code-one