function maxRetryTracker(max) {
    let attempts = 0;
    function tryagain(testname) {
        attempts++;
        if (attempts > max ) {
            return "Testcase exceeded" + max;
        }
        return "Wow" + max;
    };
    return tryagain;

}

let runTCRetry = maxRetryTracker(3);
console.log(runTCRetry("login"));
console.log(runTCRetry("login"));
console.log(runTCRetry("login"));
console.log(runTCRetry("login"));