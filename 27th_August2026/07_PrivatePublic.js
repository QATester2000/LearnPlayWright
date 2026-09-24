class TeamIndia {
#WicketType;   // means this is private as we have used #. If u want to accces this outside class, it will give u undefined
Balltype; // this is public and it can be accessed outside class as well

//above are instance or class variable....

//in above lines , let is not required.
    constructor(WicketType,Balltype) {

        this.#WicketType = WicketType;
        this.Balltype = Balltype;

    }
    finaldecision() {
        console.log("You Are Not Out");
    }
}

let Team1 = new TeamIndia("LBW","NoBall");
let Team2 = new TeamIndia("LBW","Legal Delivery");

console.log(Team1.Balltype);
Team2.finaldecision();
console.log(Team1.WicketType);
