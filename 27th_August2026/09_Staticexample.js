class TestRunner {
    static totalTests = 0;
    static passCount = 0;

    constructor(name, passed) {
        this.name = name;
        TestRunner.totalTests++;

        if (passed) {
            TestRunner.passCount++;
        }
    }

    non_static_display() {
        return this.name;
    }

    static summary() { //here function is static else we need to call this function using object. currently we called this using cclass
        return TestRunner.passCount + "/" + TestRunner.totalTests + " passed";
    }
}

new TestRunner("Login", true);
new TestRunner("Signup", false);
new TestRunner("Cart", true);
new TestRunner("Checkout", true);

console.log(TestRunner.summary());