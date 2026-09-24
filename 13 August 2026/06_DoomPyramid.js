function step1(callback) {
    console.log("Open browser");
    callback();
}

function step2(callback) {
    console.log("Navigate to page");
    callback();
}

function step3(callback) {
    console.log("Click button");
    callback();
}

function step4(callback) {
    console.log("Click button");
    callback();
}

step1(function () {
    step2(function () {
        step3(function () {
            step4(function () {
                console.log("Done!");
            });
        });
    });
});


//Callback issues were greater as it is executing the fucnctions sequntially .
// nd it is not a good practice to use callback functions as it will create a callback hell. To resolve this probl
// em we can use promises and async await.