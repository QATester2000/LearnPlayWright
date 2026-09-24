// let fruit = "Banana";
// let newfruit = fruit.split("");
// let myfruit = newfruit.reverse();
// console.log(myfruit.join(""));




let fruit = "Banana"
let reminder = ""

for (i=fruit.length-1;i>=0;i--)
{
  
reminder = reminder + fruit[i];

}
console.log(reminder);