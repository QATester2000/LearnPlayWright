class Car {

    constructor (Yourcar) {
        this.name = Yourcar
    }
}

const mycar = new Car("TATA Tigor");  
const mycar1 = new Car("TATA Nexon");
console.log(mycar.name);
console.log(mycar1.name);


//this means current object reference.here it is mycar. It meas , if u are using multiple oibkect, then this will become that ibkect
//yourcar means your car
//name is atttribute.

//tata tigor is argument.

//attribute value of name becomes TATA Tigor.

//constructor will help u to create atttribute and assign the value to it when object is created.
//let mycar = new Car("TATA Tigor"); ==> here empty object is created.
// object becomes this. and this.name yourcar writes the name onto it
// and ibject comes back to you.


// this always points to object reference.for example mycar or mycar 1
//this will chgange as per the oibject wwhich is called.