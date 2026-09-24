class TestCase {
#status = "Not Run"
    static #count = 0;

    constructor(name) {
        this.name = name;
        TestCase.#count++;
    }
    run(pass) {
        this.#status = pass ? "PASSED" : "FAILED";
    }
    getStatus() { 
        return this.#status;
     }

     static getcount() {
        return TestCase.#count
     }
    // setStatus(v) {
    //     throw new Error("status is read-only — call run()");
    // }
}

const tc = new TestCase("login");
tc.run("pas");
console.log(tc.getStatus());
console.log(TestCase.getcount());

//private variabvles are accessible throgh functions only like getcount getstatus.
//static variables are accessible through static functions.
