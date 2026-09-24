class mybank {
    #balance;
    constructor (name,balance) {
        this.name = name;
        this.#balance = balance;
    }

    revealbalance(balance) {
        return this.#balance;
    }
    setbalance(balance,cashier) {
        if(cashier) {
           return this.#balance=balance;
        }
        else {
             console.log("Not allowed");
        }
    }
}

let mybankaccount = new mybank("Ketan",10000);
// console.log(mybankaccount.name);
// console.log(mybankaccount.revealbalance());
mybankaccount.setbalance(1000,false);