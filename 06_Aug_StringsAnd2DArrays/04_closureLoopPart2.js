function makecounter(start = 0) {
    let count = start ;
    return {
        increment () {count++ ; },
        get() {return count}
            
};
}

let counter  = makecounter(0);
counter.increment();
counter.increment();
console.log(counter.get());