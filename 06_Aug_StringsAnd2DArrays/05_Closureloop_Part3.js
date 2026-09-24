function  maxlimit(max) {
    let call = 0;
    function check() {

        call++;
        
        return call <= max;

    }
    return check;
}

let limiter = maxlimit(3);
limiter();   // we can use this because limited itself is check function now...
console.log(limiter());
console.log(limiter());
//console.log(limiter());