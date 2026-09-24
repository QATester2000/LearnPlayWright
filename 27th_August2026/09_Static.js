//static means it beloings to class not the object
//if something belongs to class, it will also belong to object
//static is somehing which is common to all the objects. if one object changes the value, then oither also gets impacted

class TestRunner {
    static totalTestCase = 0;  //static propoerty
    static passCount = 0; //static property

    constructor(name, passed) {
        this.name = name;
        TestRunner.totalTestCase++;  //totalTestCase is declared as static hence it belogns to class. hence we haev writeen classname.totalTestcase

        if (passed) {
            TestRunner.passCount++;
        }
    }
}

let t1 = new TestRunner("loginTest", true);
let t2 = new TestRunner("signTest", false);
let t3 = new TestRunner("dashboardTest", true);
let t4 = new TestRunner("supportTest", true);

console.log(TestRunner.totalTestCase);  //totalTestCase is declared as static hence it belogns to class. hence we haev writeen classname.totalTestcase
console.log(TestRunner.passCount); //totalTestCase is declared as static hence it belogns to class. hence we haev writeen classname.passcount
// name - non static