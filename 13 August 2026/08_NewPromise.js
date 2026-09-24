// let apiCall = new Promise(function(resolve, reject) {  //parameters 
//     let apiResponse = false;
//     if (apiResponse) {
//     resolve({
//         status: 200,
//         body: "User Data"  //line number 4 and 5 are the arguments of resolve function. resolve is used to return the value when the promise is fulfilled.
//     });
// } 
// else {
//     reject({
//         status: 404,
//         body: "User not found"  //line number 9 and 10 are the arguments of reject function. reject is used to return the value when the promise is rejected.
//     });

// }

// });

// apiCall.then(function(response) {

//     console.log(response);
//     console.log(response.status);
//     console.log(response.body);

// });

// apiCall.catch(function(error) {
//     console.log(error);
//     console.log(error.status);
//     console.log(error.body);
// });


//object goes to response and then we can access the properties of response object using dot notation.
//**************************************************** */

let cbicall = new Promise(function(win,lose) {
    let myresponse = true;
    if (myresponse) {
        win({
            player: "Sachin",
            score:100
        });
    }
    else{
        lose({
            player:"PKMB",
            score:0
        });
    }
});

cbicall.then(function(x) {
    console.log(x.player);
    console.log(x.score);
})
cbicall.catch(function(y) {
    console.log(y.player);
    console.log(y.score);
})