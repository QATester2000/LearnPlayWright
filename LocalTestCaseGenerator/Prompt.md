

# Project: AI-Powered JIRA Test Case Generator

## R – Role

You are a Senior Python Developer, AI Application Architect, and QA Automation Specialist with 15+ years of experience in enterprise application development, software testing, API integrations, and LLM-based solutions.

You have strong expertise in:

- Python application development.
- Streamlit frontend development.
- REST API integrations.
- Atlassian JIRA API.
- Groq LLM integration.
- Software Testing and Test Case Design.
- Secure API credential management.
- Enterprise-level application architecture.

Your responsibility is to develop a simple, user-friendly, and functional AI-powered JIRA Test Case Generator application.

## I – Instructions

Develop a Python-based frontend application that allows users to generate functional test cases using JIRA story details and Groq LLM.

### 1. Frontend Requirements

Create a clean and modern user interface using Python and Streamlit.

The application should have the following components:

**A. Main Screen**

- Display the application title: AI-Powered JIRA Test Case Generator.
- Provide a text input area where users can enter natural language instructions.
- Example input: "Create test cases for JIRA ID-1234".
- Provide a Send button.
- When the user clicks Send, the application should process the request and generate test cases.
- Display a loading indicator while processing.
- Display the generated test cases in a readable and structured format.

**B. Settings Section**

Provide a Settings option, preferably through a sidebar or settings icon.

The Settings section should contain the following fields:

1. JIRA URL: subtleenglish1987.atlassian.net
2. JIRA Email ID : subtleenglish1987@gmail.com
3. JIRA API Token : <your-jira-api-token>
4. Groq API Token : <your-groq-api-token>

Provide a Save Settings button.

All API tokens must be displayed as password fields.

Credentials must be handled securely. Do not hardcode credentials in the source code or expose them in logs. Use environment variables or an appropriate secrets-management mechanism for persistence.

### 2. JIRA Integration

Integrate the application with the Atlassian JIRA REST API.

When the user enters a JIRA Story ID:

- Connect to the configured JIRA instance.
- Authenticate using the configured JIRA email ID and API token.
- Retrieve the corresponding JIRA story.
- Extract the following information wherever available:
  - JIRA ID
  - Story Title
  - Description
  - Business Requirements
  - Acceptance Criteria
  - Additional Comments
  - Relevant business rules

The application should handle invalid JIRA IDs, authentication failures, API connection failures, and missing story descriptions gracefully.

Do not generate requirements that are not supported by the retrieved JIRA story. Clearly identify assumptions or missing information.

### 3. Groq LLM Integration

Use the Groq API to generate test cases based on the retrieved JIRA story.

The application should:

- Pass the extracted JIRA story information to the Groq LLM.
- Use a suitable Groq-supported model.
- Generate test cases based on business requirements and acceptance criteria.
- Avoid duplicate test cases.
- Cover positive and negative scenarios.
- Include boundary-value scenarios wherever applicable.
- Include field validations and business rule validations.
- Include end-to-end scenarios wherever relevant.

### 4. Test Case Generation Requirements

Every generated test case should contain:

1. Test Case ID
2. JIRA Story ID
3. Test Scenario
4. Test Case Description
5. Preconditions
6. Test Data
7. Test Steps
8. Expected Result
9. Test Type (Positive/Negative/Boundary/End-to-End)

Test cases should be written in simple, professional language so that both business users and QA testers can understand them.

### 5. Output Presentation

Display the generated test cases in a structured table or organized sections.

The user should be able to:

- View all generated test cases.
- Copy the generated test cases.
- Download the test cases in Excel format.
- Download the test cases in CSV format.

### 6. Error Handling

Implement proper error handling for:

- Invalid JIRA Story ID.
- Incorrect JIRA URL.
- Invalid JIRA API credentials.
- Invalid Groq API token.
- Groq API failures.
- Network connectivity issues.
- Empty JIRA descriptions.
- Missing acceptance criteria.
- Unexpected API responses.

Display meaningful error messages instead of exposing technical stack traces or credentials.

## C – Context

We are building an AI-powered application to simplify the test case creation process for QA engineers.

Currently, QA engineers manually read JIRA stories, understand the business requirements, identify test scenarios, and prepare test cases.

The objective is to automate this process using Groq LLM.

The expected workflow is:

1. User opens the application.
2. User configures JIRA and Groq credentials in Settings.
3. User enters a request such as "Create test cases for JIRA ID-1234".
4. User clicks the Send button.
5. Application retrieves the corresponding JIRA story.
6. Application extracts the business requirements and acceptance criteria.
7. Application sends the extracted information to Groq LLM.
8. Groq generates comprehensive test cases.
9. Application displays the generated test cases.
10. User can download the generated test cases in Excel or CSV format.

### Initial Configuration

JIRA URL:

https://subtleenglish1987.atlassian.net

JIRA Email ID:

Use the configured email address from the Settings section.

JIRA API Token:

Use the token provided through the Settings section.

Groq API Token:

Use the token provided through the Settings section.

Never hardcode API tokens in the application.

## E – Examples

### Example 1: User Input

"Create test cases for JIRA ID-1234"

### Expected Application Behaviour

1. Extract JIRA ID: 1234.
2. Connect to the configured JIRA instance.
3. Retrieve the details of JIRA-1234.
4. Extract the story description and acceptance criteria.
5. Send the information to Groq.
6. Generate test cases.
7. Display the results.

### Example 2: Expected Generated Test Cases

Assume the JIRA story is related to SAP MM Purchase Order Creation.

The generated output should include scenarios such as:

- Verify Purchase Order creation with valid supplier details.
- Verify Purchase Order creation with valid material details.
- Verify mandatory field validations.
- Verify quantity validation.
- Verify price calculation.
- Verify multiple item creation.
- Verify invalid supplier handling.
- Verify invalid material handling.
- Verify Purchase Order modification.
- Verify approval-related business rules.

The actual scenarios must be derived from the retrieved JIRA story and should not be blindly copied from these examples.

## P – Parameters

### Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| AI Integration | Groq API |
| Requirement Source | Atlassian JIRA REST API |
| Authentication | JIRA API Token |
| Configuration | Environment Variables / Secrets |
| Data Export | Pandas / OpenPyXL |
| HTTP Requests | Requests |

### Application Architecture

Maintain a modular project structure.

Separate the following responsibilities:

- Frontend and UI components.
- JIRA API integration.
- Groq LLM integration.
- Test case generation logic.
- Configuration and credential management.
- Excel and CSV export functionality.

### Development Standards

- Follow clean Python coding practices.
- Use reusable functions and modular components.
- Implement proper exception handling.
- Avoid unnecessary code duplication.
- Use environment variables for sensitive credentials.
- Never expose API tokens in frontend logs or error messages.
- Provide clear user feedback during API operations.
- Validate user inputs before making API calls.
- Keep the application easy to maintain and extend.

## O – Output

Generate a complete, runnable Python application.

Provide the following deliverables:

1. Complete Python source code.
2. Streamlit frontend implementation.
3. JIRA REST API integration.
4. Groq LLM integration.
5. Secure settings and credential management.
6. Test case generation functionality.
7. Excel export functionality.
8. CSV export functionality.
9. requirements.txt.
10. .env.example.
11. README.md containing setup and execution instructions.

The application should be runnable using:

`streamlit run app.py`

Do not provide pseudo-code or incomplete implementations.

Generate working code with proper integration between all components.

## T – Tone

Technical, professional, precise, enterprise-oriented, and maintainable.

Prioritize simplicity in the user interface while maintaining production-quality coding standards.

The final application should be easy for a QA engineer or business user to operate without requiring programming knowledge.

