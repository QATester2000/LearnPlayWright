import { test, expect } from '@playwright/test';

test('has title', async ({ page }) => {
    await page.goto('https://playwright.dev/');  // calling promise function

    // Expect a title "to contain" a substring.
    await expect(page).toHaveTitle(/Playwright/); //calling promise function
});

//Rules 1
//every test has a async function in between as a normal callback function
///every command with await whichever has a promise.
//goto function returns promise here...u have to hover the mouse on function. if it returns the promise, then use await else do not use


// Either u  can use  to declare a promise
let apicall = new Promise(function(resolve,reject) {
    resolve({
        status:200,
        body:"user data"
    })
});

apicall.then(function(data) {
    console.log(data.status);
})

// Or u can use a promise

let authcheck = Promise.resolve("all okay");
authcheck.then(function(mydata)
{
    console.log(mydata);
});
