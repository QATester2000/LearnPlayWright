function Order(Summary,Expectcallback) {
    console.log(Summary);
    Expectcallback();
}

Order("Order placed successfully", () => {
    console.log("Order is being processed");
}); 


function Order1(Summary,Expectcallback1) {
    console.log(Summary);
    Expectcallback1();
}

Order1("Order placed successfully", () => {
    console.log("Order is being processed");
}); 


function mylearning(learningscore,learningresult) {
    let learningapetite = learningscore > 200?"Keep Learning":"Need to learn more";
    learningresult(learningapetite);
}

mylearning(200,(learninghack) => {
    console.log(learninghack);
})
