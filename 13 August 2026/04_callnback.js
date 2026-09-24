// function openBrowser(callback) {
//     console.log("Opening the browser");

//     setTimeout(function() {
//         console.log("Browser opened");
//         callback();
//     }, 500);
// }


// openBrowser(function() {
//     console.log("Next step");
// });

// //here first open browser function is called then it will wait for 500ms and then it will call the callback function which is passed as a parameter to openBrowser function.

//  function openBroser(timer, ClickonBrwoser) {
//     console.log("Opening the Browser");
//     setTimeout(function() {
//         console.log("Browser opened");
//         ClickonBrwoser();
//     },500);


//  }

//  openBroser(5,() => {
//     console.log("Next step");
//     })


    //here 5 and () are arguments passed to openBroser function. 5 is the timer and () is the callback function which will be called after 500ms.
//to resolve this problem of timeout we can use promises and async await.
// in function definitio, we do not close the function with () but in function call we close the function with ().
// function myscore (myscore,yourscore) {
//     let x = myscore > 50 ? "Pass" : "Fail";
//         console.log("Calculating score Initial...");
//     setTimeout(function() {
//         console.log("Calculating score...");
//         yourscore(x);
//     },900);
// }

// myscore(70,function(y)
// {
// console.log(y); // Output: Pass
// }   )
   

function worldcuploading(Teams,cricketscore) {
    let NumberofTeams = Teams > 10? "FullQuota" : "Not enough Quota";
    console.log("Calculating the quota based on teams participating...");
    setTimeout(function() {
        console.log("loading the quota of the teams....");
        cricketscore(NumberofTeams);
    },12000);

}

//worldcuploading(12,(TeamsNumbers) => { console.log(TeamsNumbers)})
worldcuploading(9,function(k) {
    console.log(k);
})