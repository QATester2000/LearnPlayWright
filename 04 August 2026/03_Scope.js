var a = 10;

function myFunction() {
    var a = 20;
    console.log(a);
    if (true) { 
       var a = 30;
       console.log(a); // Output: 30
    }
    console.log(a); // Output: 30
}


myFunction();
console.log(a); // Output: 10

// var is a function scoped variable, which means it is accessible within the function it is defined in. In this case, the variable a is defined within the myFunction function, so it is only accessible within that function. The variable a defined outside of the function is not affected by the changes made to the variable a within the function.