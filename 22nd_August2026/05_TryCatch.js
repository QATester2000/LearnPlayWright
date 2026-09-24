async function testAPI() {
    try {
        let result = await Promise.reject("503 Service Unavailable");
        console.log('Result', result);
    } catch (error) {
        console.log('Error', error);
    } finally {
        console.log("Clean up!!");
    }
}


// try this promise . if this promise is rejected then use the catch
testAPI();


async function myscore() {
    try {
        let score = await Promise.reject("India is 303 runs ahead of Australia");
        console.log(score);
    }
    catch(error)
    {
        console.log(error);
    }
    finally {
        console.log("I will print the final score at stumps");
    }
}

myscore();


// score will not be printed as promise is rejected
