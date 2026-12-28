async function getresults() {
   // return "Pass";
    return Promise.reject("Pass");
}

getresults().catch(function(variable) {
    console.log(variable);
});


async function getresults1() {
   // return "Pass";
    return Promise.resolve("Pass");
}

getresults1().then(function(variable) {
    console.log(variable);
});

//Async function ahs a responsibility that they will have certain promise 
