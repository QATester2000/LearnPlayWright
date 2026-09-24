let p = new Promise(function (resolve, reject) {
    resolve(42);
});

p.then(function (value) {
    console.log("Answer:", value);
});


let k = new Promise(function (resolve, reject) {
    reject("Something broke");
});

k.catch(function (err) {
    console.log("Caught:", err);
});

let c = Promise.resolve(5);

c.then(function (val) {
    return val * 10;
}).then(function (val) {
    console.log("Result:", val);
});

Promise.resolve(1)
    .then(function (val) {
        console.log(val);
        return val + 1;  //here the 
    })
    .then(function (val) {
        console.log(val);
        return val + 1;
    })
    .then(function (val) {
        console.log(val);
    });


    Promise.reject("Test failed")
    .then(function (data) {
        console.log("Data:", data);
    })
    .catch(function (err) {
        console.log("Error:", err);
    })
    .finally(function () {
        console.log("Cleanup done");
    });