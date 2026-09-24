Cricketscore =(totalScore,callback) => {
    let score = totalScore;
    callback(score);
};


Cricketscore(100, function(score){
    console.log("Your score is : " + score);
})


//Very very important to understand the below code snippet. it is used in Playwright and other frameworks. It is used to pass the function as a parameter to another function.
//when all pre-requisites are done then call back function is called.

const Propertyrate = (Rate, BuyCapacity) => {
    let x = Rate > 2500 ? "Too much Expensive": "Affordable";
    BuyCapacity(x);
}

Propertyrate(10000,function(x)
{
    console.log(x);
}
)

const mypropertyrate = function(sRates, Propertychecker) {
    let myrate = sRates > 20000? "Too much Expensive" : "Affordable";
    Propertychecker(myrate);
}

mypropertyrate(3000,function(Verdict){
    console.log(Verdict);
})
