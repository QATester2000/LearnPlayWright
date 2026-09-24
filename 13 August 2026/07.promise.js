let order = new Promise(function(resolve, reject) {

    let foodready = true

    if (foodready) {
        resolve("Pizza is delivered!");
    }
    else {
        reject("Order cancelled");
    }

});

console.log(order);

//here on line number 1, resolve and reject and parameters of promise function. resolve is used when the promise i
// s fulfilled and reject is used when the promise is rejected.
//here on line number 6 or 9 , those are the arguments of resolve and reject functions. resolve is used to return the value when the promise is fulfilled and reject is used to return the value when the promise is rejected.

let MyFruit = new Promise(function(Sweet,Sour) {
    let fruit = "Mango";
    if (fruit==="Mango") {
        Sweet("Mango is sweet");
    }
    else {
        Sour("Juice is sour");
    }
    }
)

console.log(MyFruit);

let mynewcar = new Promise(function (expensive, cheap) {
let car = "BMW";
if (car === "BMW") {
    expensive("BMW is expensive");
}
else 
{
    cheap("Car is cheap");
}

});

console.log(mynewcar);
mynewcar.then(function(result)
{console.log(result);})



mynewcar.then((x) => {console.log(x);})
mynewcar.catch(function(y){
    console.log(y);
    
})


