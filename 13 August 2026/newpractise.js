let k;
function openBrowser(k) {
     k= new Promise(function (resolve) {
        resolve("Browser opened!");
    });
}

async function runLoginFlow() {
    let p;
    let msg1 = await openBrowser(p);
    console.log("Step 1:", msg1);

    }

runLoginFlow();