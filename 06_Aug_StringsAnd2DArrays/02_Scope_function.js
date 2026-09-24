var x =100;
function fruits() {
var x = 10;
    myfruits();

    function myfruits() {
        let y = 20;
        var x = 10;
        console.log(x);
    }
}

//var x = 10;

fruits();
console.log(x);
// 
//  variable value can be remembered inside the function also even if outer function is finisghed executing.