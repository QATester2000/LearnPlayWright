class Car {
    #engine;

    constructor(name, engineName) {
    this.name = name;
    this.#engine = engineName;
  }

   mycar(car) {
    return this.#engine;
  }


}

let tesla = new Car("Tesla", "V8");
console.log(tesla.name);
//console.log(tesla.#engine);  // error as engine is private

console.log(tesla.mycar("Honda")); //u are able to access engine value since u have created functions. private values can be accessed becoz of encapsulated finctions
