let apiCall = new Promise(function(resolve, reject){
    resolve({ status: 200 });

})

apiCall.then(function(data){
    console.log(data);
}).catch(function(error){
    console.log(error);
}).finally(function(){
    // Always Executed!
    console.log("I will be executed anyhow!!");
})

// status :200 will be given to data

//Java script is Asynchronous programming language. 
// It means that it will not wait for the previous line of code to be executed and 
// it will move to the next line of code. So, if we want to wait for the previous line of code to be executed
//  then we can use promise. 
// Promise is a way to handle asynchronous operations in JavaScript.
//  It is a placeholder for a value that will be available in the future.
//  It can be in one of three states: pending, fulfilled, or rejected.

//whenever there is a situation if it is resolved or rejected then we can use promise.

let newcountrycall = new Promise(function(UK,US)
{
UK("Make UK Great Again");
}

)
newcountrycall.then(function(data){
console.log(data);}
)

let newsportscalling = new Promise(function(sport1,sports2)
{
    let mysport = "cricket"
    if (mysport === "cricket") {
    sport1({
        instrument1:"Bat",
        instrument2:"Ball",
        instrument3:"Stumps"
    })
    }
    else{
    sports2({
        instrument1:"Racket",
        instrument2:"shuttle"
    })}
})

newsportscalling.then(function(sportsdata) {
    console.log(sportsdata);
    console.log(sportsdata.instrument1);
})