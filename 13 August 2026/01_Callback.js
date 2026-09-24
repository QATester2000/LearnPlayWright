function myscore (myscore,yourscore) {
    let x = myscore > 50 ? "Pass" : "Fail";
    yourscore(x);    
}   

result = myscore(70,function(y)
{
console.log(y); // Output: Pass
}
)

//first 70 


function WorldcupScore(myTeam, IPLTeam) {
    let x= myTeam === "RCB"? "You Are Virat Kohli Fan": 'You are not Virat Kohli fan';
    IPLTeam(x);
}


IPLfranchise = WorldcupScore("RCB", function(k)
{
    console.log(k);
})

