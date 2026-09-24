//those test cases which are passed sometimes and in  next iteration it fails.

let attempt = 0;

function flakyAPI() {
    attempt++;

    if (attempt <= 3) {
        return Promise.reject("Attempt " + attempt + ": failed");
    }

    return Promise.resolve("Attempt " + attempt + ": success!");
}

async function retryTesting(maxRetries) {
    for (let i = 1; i <= maxRetries; i++) {
        try {
            let result = await flakyAPI();
            console.log('Pass Promise!, I will exit also', result);
        } catch (error) {
            console.log('Fail Promise!', error);
        }
    }
}

retryTesting(5);