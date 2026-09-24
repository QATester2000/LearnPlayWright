function calculate(a, b, operation) {
    return operation(a, b);
}

let sum = calculate(10, 5, function (x, y) {
    return x + y;
});

console.log(sum);


//when operation is called then it becomes function(10,5) and second line becomes return 15 and this will return to
//5th line and sum becomes 15 which is what we priting.