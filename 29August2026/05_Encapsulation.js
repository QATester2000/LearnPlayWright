class Environment {
    constructor(name = "staging", port = 3000) {  // these are the constructors with default param
        this.name = name;
        this.port = port;
    }

    getURL() {
        return "http://" + this.name + ":" + this.port;
    }
}

let env1 = new Environment();
let env2 = new Environment("production", 8080);

console.log(env1.getURL());
console.log(env2.getURL());