// one constructor one class. Mutliple constructor are not advisable or recommended
// it runs onece per object.

//Multiple examples or Real Examples

class Team {

    constructor (PlayerName, MatchType, Venue) {

        this.name = PlayerName;
        this.Match =  MatchType;
        this.city = Venue;
    }

    display() {
        console.log(this.name+"|"+" "+this.Match+" "+"|"+" "+this.city);
        
    }
}

let player1 = new Team("Sachin","OneDay","Mumbai");
let player2 = new Team("Virat","T20","Nagpue");

player1.display();
player2.display();

//this points to object reference which is player1 and player2