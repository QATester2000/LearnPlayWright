const data = {
    name : "Ketan",
    Age: 38,
      Score() {
        return data.Age;
    }
}

let k = data.Score();
console.log(k);
console.log(data.Age);