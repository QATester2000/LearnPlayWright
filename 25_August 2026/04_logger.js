import {log2} from "./03_DefaultLog.js";  // no curly braces if we need to import 1 parameter. if more than 1 then use import { a,b,c }
log2("ketan");      


//here we haev used curly braces even if we wanted to import only 1 paramter becoz in other file, there was default export
//bcoz of default export, if we do not give any bracket, it will always go to default export .
// we wanted the program to go to another export hence we used curly braces

// "./" is a ;linux commnad


import {greet} from "./06_Aug_StringsAnd2DArrays/01_Basic.js";
greet("ketan");


//u can export functions, variables, classes,

//if there are multiple functions, do not export them one by one. Add them in classes and export that class.