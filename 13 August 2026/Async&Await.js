//People have promise and callback hence people prefer async nd await.
//Async and await is a syntactic sugar built on top of promises. It makes asynchronous code look and behave like synchronous code. It allows us to write asynchronous code in a more readable and maintainable way, without the need for chaining .then() or using callbacks.
//Async code: it is a code that allowes a program to wait for a long task which is a promise. 
// It prevents program from freezing.
//Playwright is async in nature and java script execute the code one by one. 
//means code that we see go to URL in async , it takes time to load . so jave script continues to run other code instead of freezing 
//the application. so we can use async and await to wait for the promise to be resolved or rejected before moving on to the next line of code.

//Timers Events and network requests are examples of asynchronous operations.

//any function which returns a promise can be used with async and await.
//await will be put means wait for the promise to be resolved or rejected before moving on to the next line of code.

function openBrowser() {
    return new Promise(function (resolve) {
        resolve("Browser opened!");
    });
}

function goToLogin() {
    return new Promise(function (resolve) {
        resolve("Login page loaded");
    });
}

function enterCredentials() {
    return new Promise(function (resolve) {
        resolve("Credentials entered");
    });
}

function clickLogin() {
    return new Promise(function (resolve) {
        resolve("Logged in successfully");
    });
}

async function runLoginFlow() {
    let msg1 = await openBrowser();
    console.log("Step 1:", msg1);

    let msg2 = await goToLogin();
    console.log("Step 2:", msg2);

    let msg3 = await enterCredentials();
    console.log("Step 3:", msg3);

    let msg4 = await clickLogin();
    console.log("Step 4:", msg4);
}

runLoginFlow();