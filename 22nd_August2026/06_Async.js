function apiCall(name) {
    return new Promise(function (resolve) {
        setTimeout(function () {
            resolve(name + " 200 Ok!");
        }, 1000);
    });
}

async function yourname() {
let k1 = await apiCall("ketan");
console.log(k1);
}

yourname();

// u have got the value of promise as u have used aync and await. however if u have used below code , then u would not have got promise value

// let l = apicall("ketan");
//console.log(l);

//but if u wud havbe used following code , return value could be "ketan 200 ok!"

let mycalling = apiCall("ketan");
mycalling.then(function(yourvariable) {
    console.log(yourvariable);
})