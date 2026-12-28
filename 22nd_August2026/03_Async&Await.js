async function runTest() {

    let result = await Promise.resolve("Login test passed");  //this is calling a promise, always use await . this is promise function
    console.log(result);

    let result2 = await Promise.resolve("Dashboard test passed"); // this is calling a promise, aleways use await.this is promise function
    console.log(result2);
}

//any async function will be there , it will aleays have a promise. 
// whn u call that promise , u will always use await

//for any Promise, it will be aleways resolved., rejected or in progreees
// to execute these promises in sequence, we will use await.

